"""Pinterest collector (WORKING).

Fetches trending search keywords from the Pinterest Trends API and
yields one observation per (canonical attribute, week) with
``source_category='pinterest'``. Pinterest search interest is
visual-discovery demand: what people are actively looking for on the
platform where fashion trends get saved and spread.

Which Pinterest endpoint, and why (verified against Pinterest's
developer docs and live-account reports, Dec 2026):
- The pin search endpoints cannot search Pinterest by keyword.
  ``GET /v5/search/pins`` searches only the authenticated account's
  own pins. ``GET /v5/search/partner/pins`` returns the top 10 pins
  for a term, but it is a beta "not available to all apps", scoped to
  approved commerce and catalog partners, and its summarised pins
  carry no save or engagement counts. Neither one is a general
  keyword search, so neither can feed a trend engine.
- The Trends API (``GET /v5/trends/keywords/{region}/top/{trend_type}``)
  is the only official endpoint that returns trend data for arbitrary
  keywords. It returns the top trending search keywords for a region,
  each with week-over-week, month-over-month and year-over-year
  growth percentages and a weekly ``time_series`` of relative search
  volume (0-100 index) for the past year. The ``include_keywords``
  filter is listed in the docs but live-account reports say the
  endpoint ignores it, so this collector passes it and ALSO filters
  the returned keywords against the vocabulary itself.
- Trend types called: ``growing`` (high upward growth over the last
  quarter) and ``monthly`` (high search volume in the last month).
  Two calls per run, merged by keyword, so a keyword that is rising
  or high-volume is captured. Region is ``US``; the trends endpoint
  works fully for US on Trial access.
- Scope required: ``user_accounts:read``. Rate limit category is
  ``trends_read``: 1,000 calls a day on Trial access, 60 a minute on
  Standard. A run makes 2 trends calls plus 1 token refresh, far
  inside Trial limits, so Trial access is enough to start.

Auth and the refresh-token rotation (read this before debugging):
- Pinterest uses OAuth 2.0 Authorization Code. The access token
  (``pina`` prefix) lasts 30 days. The continuous refresh token
  (``pinr`` prefix) lasts 60 days and is refreshable indefinitely,
  but it ROTATES: every refresh returns a new refresh token and the
  old one stops working. A collector that refreshes on every run
  must persist the new refresh token or the chain breaks after the
  first refresh.
- This collector persists the refresh token in the database
  (``collector_tokens`` table, key ``pinterest_refresh_token``).
  On each run it reads the stored refresh token (falling back to the
  ``PINTEREST_REFRESH_TOKEN`` env var for the first run), exchanges
  it for a fresh access token and a new refresh token, and saves the
  new refresh token to the DB before collecting. Jojo sets the three
  env vars once (app id, app secret, initial refresh token) and the
  collector keeps itself authorised after that.
- If the stored refresh token fails (401 or invalid_grant), the
  collector falls back to the env var refresh token once. If both
  fail, it raises a clear error telling Jojo to re-authorise and
  update ``PINTEREST_REFRESH_TOKEN`` in Render.

Volume mapping (the index is relative, not absolute):
- Each keyword's ``time_series`` is a weekly 0-100 index, normalised
  independently per keyword (100 is that keyword's own peak). It is
  never an absolute search count, so it must not be treated as one.
- Each keyword's weekly points are bucketed by week (Monday). The
  observation volume is that weekly index divided by the keyword's
  own hottest weekly index in the fetched window, so volume is a
  per-term heat index from 0 to 1: 1.0 means the keyword is at its
  own recent peak. A niche term at its own peak reads 1.0 just like
  a big term at its own peak; the signal is how hot the term is
  relative to itself.
- Where several Pinterest keywords match the same canonical attribute
  in the same week, the observation takes the MAX heat across them,
  so one observation per (canonical, week) is produced and a trend
  with several matching keywords does not inflate its volume.
- Velocity is unaffected by this normalization: it is a growth ratio
  between weeks, and dividing by a constant cancels out.
- The weekly volume from Pinterest is at most 1.0, so Pinterest
  contributes modestly to the volume component and mainly informs
  velocity (is interest rising?) and breadth (the "pinterest" source
  category).

Covers: observations deliberately carry NO image URL. The shared
``persist_observations`` writes the freshest observation image per
trend into the cover table, and the trend covers are curated
high-fashion photos; a search keyword has no image to contribute.
The keyword is recorded as the article title. Note the Trends API
returns keywords, not pins, so there is no pin URL to record.

Access: OAuth, read ONLY from the ``PINTEREST_APP_ID``,
``PINTEREST_APP_SECRET`` and ``PINTEREST_REFRESH_TOKEN`` environment
variables (the refresh token is then kept in the DB). No real
credentials exist for this project. Do not invent any and do not put
any key-like value anywhere. Tokens are obtained at runtime and never
logged. ``collect()`` raises a clear error when the credentials are
absent.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from ..engine.normalize import normalize_attribute
from ..engine.score import week_start
from ..engine.types import Observation as EngineObservation
from ..models import CollectorToken
from .base import Collector
from .rss import ATTRIBUTE_TYPES, match_attributes

logger = logging.getLogger(__name__)

API_BASE = "https://api.pinterest.com/v5"
TOKEN_URL = f"{API_BASE}/oauth/token"
TRENDS_BASE = f"{API_BASE}/trends/keywords"

# Region for the trends endpoint. US works fully on Trial access.
REGION = "US"
# Trend types called per run: rising terms and high-volume terms.
TREND_TYPES: tuple[str, ...] = ("growing", "monthly")
# Max keywords per trends call (the API caps results at 50).
TRENDS_LIMIT = 50
# Only points from the last N days count, matching the engine's
# 4-week recent window (recency half-life 14 days).
RECENT_DAYS = 28

# DB key for the stored Pinterest refresh token.
TOKEN_DB_KEY = "pinterest_refresh_token"

# Search keywords: the canonical attribute vocabulary. Passed as
# include_keywords (the endpoint may ignore it; the collector also
# filters the returned keywords against the vocabulary itself).
SEARCH_KEYWORDS: list[str] = sorted(ATTRIBUTE_TYPES)


class PinterestAPIError(RuntimeError):
    """An error from the Pinterest API, with the HTTP status attached."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def _point_value(point: dict) -> float | None:
    """The 0-100 index of one time_series point.

    The field is ``index`` in the documented shape; ``value`` is
    accepted as a fallback in case the live shape differs.
    """
    for key in ("index", "value"):
        raw = point.get(key)
        if raw is None:
            continue
        try:
            return float(raw)
        except (TypeError, ValueError):
            continue
    return None


def _trends_list(body: dict) -> list[dict]:
    """The keyword rows of a trends response.

    The v5 list shape is ``items``; ``trends`` and ``data`` are
    accepted as fallbacks in case the live shape differs.
    """
    for key in ("items", "trends", "data"):
        rows = body.get(key)
        if isinstance(rows, list):
            return rows
    return []


class PinterestCollector(Collector):
    source = "pinterest"
    source_category = "pinterest"

    def __init__(
        self,
        app_id: str | None = None,
        app_secret: str | None = None,
        refresh_token: str | None = None,
        access_token: str | None = None,
        now: datetime | None = None,
    ):
        self.app_id = (
            app_id if app_id is not None else os.environ.get("PINTEREST_APP_ID", "")
        )
        self.app_secret = (
            app_secret
            if app_secret is not None
            else os.environ.get("PINTEREST_APP_SECRET", "")
        )
        self.refresh_token = (
            refresh_token
            if refresh_token is not None
            else os.environ.get("PINTEREST_REFRESH_TOKEN", "")
        )
        # Set by ensure_access_token (run_ingest path) or passed in
        # directly (tests). collect() requires it to be set.
        self._access_token = access_token
        self.now = now or datetime.now(timezone.utc)

    def _post_token(self, payload: dict) -> dict:
        """One POST to the Pinterest OAuth token endpoint."""
        data = urllib.parse.urlencode(payload).encode("utf-8")
        credentials = base64.b64encode(
            f"{self.app_id}:{self.app_secret}".encode("utf-8")
        ).decode("utf-8")
        req = urllib.request.Request(
            TOKEN_URL,
            data=data,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise PinterestAPIError(
                f"Pinterest token request failed with HTTP {exc.code}: {exc.reason}",
                status=exc.code,
            ) from exc
        except urllib.error.URLError as exc:
            raise PinterestAPIError(
                f"Pinterest token request failed: {exc.reason}"
            ) from exc

    def _read_stored_refresh_token(self, db: Session | None) -> str | None:
        """The refresh token saved in the DB by a previous run, if any."""
        if db is None:
            return None
        row = db.get(CollectorToken, TOKEN_DB_KEY)
        return row.value if row is not None else None

    def _save_refresh_token(self, db: Session | None, value: str) -> None:
        """Persist the rotated refresh token so the next run can use it."""
        if db is None:
            return
        db.merge(
            CollectorToken(
                key=TOKEN_DB_KEY,
                value=value,
                updated_at=datetime.now(timezone.utc),
            )
        )
        db.commit()

    def ensure_access_token(self, db: Session | None = None) -> str:
        """Exchange the refresh token for a fresh access token.

        Tries the DB-stored refresh token first, then the env var one.
        Saves the rotated refresh token to the DB so the next run can
        use it. Raises a clear error when no usable refresh token
        exists, so Jojo knows to re-authorise.
        """
        if self._access_token:
            return self._access_token
        if not self.app_id or not self.app_secret:
            raise RuntimeError(
                "Pinterest collector is not configured: set the "
                "PINTEREST_APP_ID and PINTEREST_APP_SECRET environment "
                "variables (Pinterest developer app credentials) to "
                "enable it."
            )
        candidates: list[str] = []
        stored = self._read_stored_refresh_token(db)
        if stored:
            candidates.append(stored)
        if self.refresh_token and self.refresh_token not in candidates:
            candidates.append(self.refresh_token)
        if not candidates:
            raise RuntimeError(
                "Pinterest collector is not configured: set the "
                "PINTEREST_REFRESH_TOKEN environment variable (from the "
                "one-time OAuth authorisation) to enable it."
            )
        last_error: Exception | None = None
        for candidate in candidates:
            try:
                body = self._post_token(
                    {
                        "grant_type": "refresh_token",
                        "refresh_token": candidate,
                    }
                )
            except PinterestAPIError as exc:
                last_error = exc
                # A rejected refresh token (401 or invalid_grant) means
                # that token is dead; try the next candidate.
                if exc.status in (400, 401):
                    logger.warning(
                        "Pinterest refresh token rejected (HTTP %s); "
                        "trying the next candidate",
                        exc.status,
                    )
                    continue
                raise
            access_token = body.get("access_token") or ""
            new_refresh_token = body.get("refresh_token") or ""
            if not access_token:
                raise PinterestAPIError(
                    "Pinterest token exchange returned no access token"
                )
            self._access_token = access_token
            if new_refresh_token:
                # Rotation: persist the new refresh token now, before
                # any later step can fail and lose it.
                self._save_refresh_token(db, new_refresh_token)
                self.refresh_token = new_refresh_token
            return access_token
        raise PinterestAPIError(
            "Pinterest authorisation failed: every refresh token was "
            "rejected. Re-authorise the Pinterest app and update "
            "PINTEREST_REFRESH_TOKEN in Render. Last error: "
            f"{last_error}"
        )

    def run_ingest(self, db: Session) -> dict:
        """Refresh the access token, then run the normal ingest."""
        self.ensure_access_token(db)
        return super().run_ingest(db)

    def _get(self, url: str, params: dict) -> dict:
        """One authenticated GET against the Pinterest API v5."""
        query = urllib.parse.urlencode(params, doseq=True)
        req = urllib.request.Request(
            f"{url}?{query}",
            headers={"Authorization": f"Bearer {self._access_token}"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise PinterestAPIError(
                f"Pinterest API request failed with HTTP {exc.code}: {exc.reason}",
                status=exc.code,
            ) from exc
        except urllib.error.URLError as exc:
            raise PinterestAPIError(
                f"Pinterest API request failed: {exc.reason}"
            ) from exc

    def _trends(self, trend_type: str) -> list[dict]:
        """Trending keyword rows for one trend type."""
        url = f"{TRENDS_BASE}/{REGION}/top/{trend_type}"
        body = self._get(
            url,
            {
                "include_keywords": SEARCH_KEYWORDS,
                "limit": TRENDS_LIMIT,
            },
        )
        return _trends_list(body)

    def _fetch_trends(self) -> dict[str, dict]:
        """Trending keywords merged across trend types, keyed by keyword.

        A trend type that fails (other than auth) is logged and the run
        continues with the rest. An auth failure (401/403) fails fast
        with a clear error instead of burning the remaining calls.
        """
        merged: dict[str, dict] = {}
        failures = 0
        last_error: str | None = None
        for trend_type in TREND_TYPES:
            try:
                rows = self._trends(trend_type)
            except PinterestAPIError as exc:
                if exc.status in (401, 403):
                    raise RuntimeError(
                        "Pinterest API key rejected "
                        f"(HTTP {exc.status}): the Pinterest access token "
                        "is invalid or the app lacks the "
                        "user_accounts:read scope. Re-authorise the "
                        "Pinterest app. Failing fast instead of burning "
                        "the remaining calls."
                    ) from exc
                logger.warning(
                    "Pinterest trends failed for %s: %s", trend_type, exc
                )
                failures += 1
                last_error = str(exc)
                continue
            for row in rows:
                keyword = (row.get("keyword") or "").strip()
                if keyword and keyword not in merged:
                    merged[keyword] = row
        if not merged and failures == len(TREND_TYPES):
            raise RuntimeError(
                "Pinterest ingest failed: every trends call failed. "
                f"Last error: {last_error}"
            )
        return merged

    def collect(self) -> list[EngineObservation]:
        if not self._access_token:
            raise RuntimeError(
                "Pinterest collector is not configured: no access token. "
                "Run it through run_ingest (which refreshes the token) "
                "or pass an access_token, and set PINTEREST_APP_ID, "
                "PINTEREST_APP_SECRET and PINTEREST_REFRESH_TOKEN in "
                "Render."
            )
        trends = self._fetch_trends()
        cutoff = self.now - timedelta(days=RECENT_DAYS)
        # (canonical, week-Monday) -> max heat index across keywords.
        heat: dict[tuple[str, str], float] = {}
        # (canonical, week-Monday) -> raw variant that matched.
        variants: dict[tuple[str, str], str] = {}
        # (canonical, week-Monday) -> Pinterest keyword for the title.
        keywords: dict[tuple[str, str], str] = {}
        for keyword, row in trends.items():
            matches = match_attributes(keyword)
            if not matches:
                continue
            series = row.get("time_series") or []
            points: list[tuple[datetime, float]] = []
            for point in series:
                if not isinstance(point, dict):
                    continue
                date_raw = point.get("date") or ""
                value = _point_value(point)
                if not date_raw or value is None:
                    continue
                try:
                    # The date is the END of the week (ISO-8601).
                    stamp = datetime.fromisoformat(
                        str(date_raw).replace("Z", "+00:00")
                    )
                except (TypeError, ValueError):
                    continue
                if stamp.tzinfo is None:
                    stamp = stamp.replace(tzinfo=timezone.utc)
                if stamp < cutoff:
                    continue
                points.append((stamp, value))
            if not points:
                continue
            hottest = max(value for _, value in points)
            if hottest <= 0:
                continue
            for stamp, value in points:
                week = week_start(stamp).date().isoformat()
                for canonical, variant in matches.items():
                    key = (canonical, week)
                    heat_index = value / hottest
                    if heat_index > heat.get(key, 0.0):
                        heat[key] = heat_index
                        variants[key] = variant
                        keywords[key] = keyword
        observations: list[EngineObservation] = []
        for (canonical, week), heat_index in sorted(heat.items()):
            slug = canonical.replace(" ", "-")
            observations.append(
                EngineObservation(
                    id=f"pinterest-{slug}-{week}",
                    attribute=variants[(canonical, week)],
                    attribute_type=ATTRIBUTE_TYPES.get(
                        canonical,
                        normalize_attribute(canonical),
                    ),
                    canonical_attribute=canonical,
                    source="Pinterest Trends",
                    source_category="pinterest",
                    timestamp=f"{week}T00:00:00Z",
                    volume=heat_index,
                    sentiment=0.0,
                    # No image_url on purpose: persist_observations
                    # writes the freshest observation image per trend
                    # into the cover table, and the covers are curated
                    # photos, not pin images. The Trends API returns
                    # keywords, not pins, so there is no pin URL.
                    article_title=keywords[(canonical, week)] or None,
                )
            )
        return observations


def run_ingest(db) -> dict:
    """Run the Pinterest collector: fetch, write observations to the DB,
    recompute scores, and record an IngestionRun."""
    return PinterestCollector().run_ingest(db)
