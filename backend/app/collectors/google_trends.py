"""Google Trends collector (WORKING).

Fetches search interest per tracked trend keyword from Google Trends
and yields one observation per (keyword, week) with
``source_category='search'``. Search interest is intent that precedes
buying, so it is the demand signal the other collectors cannot see.

Which access approach, and why (verified against the Trends website
behavior and the pytrends replacement writeups, Dec 2026):
- There is NO official Google Trends API for the public. Google
  announced one in July 2025; it is still in alpha behind a waitlist.
- pytrends is NOT used. Its repository was archived (read-only) in
  April 2025, so the next change on Google's side will not be
  followed, and it pulls in pandas. This collector calls the same
  internal endpoints the Trends website calls, directly, with the
  standard library only (urllib plus http.cookiejar for the session
  cookie).
- The flow is the same two-step dance the website does:
  1. ``GET /trends/api/explore`` with the keywords, geo, and
     timeframe. Google answers with widgets, each carrying a token
     and a request object. Only the TIMESERIES widget is used.
  2. ``GET /trends/api/widgetdata/multiline`` with that widget's
     request and token. It returns ``timelineData`` with one point
     per day and one value per keyword.
  Every response starts with the anti-hijacking prefix ``)]}'``,
  which is stripped before parsing.
- A session cookie (NID) is required. It is obtained the same way
  pytrends does it: fetch the Trends homepage first with a browser
  User-Agent, and the cookie jar keeps it for the API calls.

Rate limiting, and the Render risk (read this before debugging):
- Google rate-limits these endpoints per IP and per session, and it
  does not publish the limits. The widgetdata endpoint is the one
  that sends 429s, and it is known to rate-limit datacenter IP
  ranges. Render runs on cloud IPs, so the first live run is the
  real test of whether Render's IPs get through. If the run fails
  with a 429, the collector raises a clear error naming it; the
  mitigations are spacing calls out, a fresh session on 429, and
  bounded retries with backoff. If 429 persists on Render, the
  options are a hosted proxy/scraper service or the official API
  waitlist, neither of which is implemented here.
- Calls are batched: up to 5 keywords per explore request (Google
  allows 5 comparison terms per request), so a run is 10 API calls
  for 25 keywords instead of 50. Calls are spaced 2 seconds apart;
  spacing matters more than headers for staying under the limit.

Volume mapping (the index is relative, not absolute):
- Google Trends returns a 0-100 index per keyword, where 100 is the
  peak for that keyword in the requested timeframe. It is never an
  absolute search count, so it must not be treated as one.
- Each keyword's daily points are bucketed by week (Monday) and
  averaged. The observation volume is that weekly average divided
  by the keyword's own hottest weekly average in the fetched
  window, so volume is a per-term heat index from 0 to 1: 1.0 means
  the keyword is at its own recent peak. A niche term at its own
  peak reads 1.0 just like a big term at its own peak; the signal
  is how hot the term is relative to itself, not how it compares
  to other terms in absolute demand.
- Velocity is unaffected by this normalization: it is a growth
  ratio between weeks, and dividing by a constant cancels out.
- The weekly volume from search is at most 1.0, so Google Trends
  contributes modestly to the volume component and mainly informs
  velocity (is interest rising?) and breadth (the "search" source
  category).

Covers: observations deliberately carry NO image URL. The shared
``persist_observations`` writes the freshest observation image per
trend into the cover table, and the trend covers are curated
high-fashion photos; a search chart has no image to contribute.
The Google Trends explore URL for the keyword is recorded as the
article URL, so the observation links back to the live chart.
"""

from __future__ import annotations

import http.cookiejar
import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from ..engine.normalize import normalize_attribute
from ..engine.score import week_start
from ..engine.types import Observation as EngineObservation
from .base import Collector
from .rss import ATTRIBUTE_TYPES

logger = logging.getLogger(__name__)

TRENDS_BASE = "https://trends.google.com"
HOMEPAGE_URL = f"{TRENDS_BASE}/?geo=US"
EXPLORE_URL = f"{TRENDS_BASE}/trends/api/explore"
MULTILINE_URL = f"{TRENDS_BASE}/trends/api/widgetdata/multiline"

HL = "en-US"
TZ = 0
GEO = ""  # Worldwide: fashion trends are global, like the other collectors.
TIMEFRAME = "today 1-m"  # Last month, daily points, then filtered to the recent window.

# Only points from the last N days count, matching the engine's
# 4-week recent window (recency half-life 14 days).
RECENT_DAYS = 28
# Google allows up to 5 comparison terms per explore request.
KEYWORDS_PER_REQUEST = 5
# Seconds between API calls. Spacing matters more than headers for
# staying under Google's per-IP rate limit.
REQUEST_DELAY = 2.0
# Backoff waits (seconds) before retrying a 429 with a fresh session.
RETRY_DELAYS = (20.0, 40.0)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)

# Search keywords: the canonical attribute vocabulary. One group of
# up to 5 per explore request; the values share a scale within a
# group, and each keyword is normalized by its own series max, so
# the grouping does not change the volume mapping.
SEARCH_KEYWORDS: list[str] = sorted(ATTRIBUTE_TYPES)


def _strip_jsonp_prefix(text: str) -> str:
    """Strip Google's anti-hijacking prefix (everything before the first ``{``)."""
    index = text.find("{")
    if index < 0:
        raise ValueError("Google Trends response contains no JSON object")
    return text[index:]


class GoogleTrendsError(RuntimeError):
    """An error from the Google Trends endpoints, with the HTTP status attached."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class GoogleTrendsCollector(Collector):
    source = "google_trends"
    source_category = "search"

    def __init__(
        self,
        now: datetime | None = None,
        sleep=None,
    ):
        self.now = now or datetime.now(timezone.utc)
        self.sleep = sleep or time.sleep
        self._opener: urllib.request.OpenerDirector | None = None

    def _new_session(self) -> urllib.request.OpenerDirector:
        """A fresh opener with a cookie jar, seeded by fetching the
        Trends homepage so the NID session cookie is set."""
        jar = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(jar)
        )
        request = urllib.request.Request(
            HOMEPAGE_URL, headers={"User-Agent": USER_AGENT}
        )
        try:
            with opener.open(request, timeout=30) as resp:
                resp.read()
        except urllib.error.HTTPError as exc:
            raise GoogleTrendsError(
                f"Google Trends homepage request failed with HTTP {exc.code}: {exc.reason}",
                status=exc.code,
            ) from exc
        except urllib.error.URLError as exc:
            raise GoogleTrendsError(
                f"Google Trends homepage request failed: {exc.reason}"
            ) from exc
        self._opener = opener
        return opener

    def _get_json(
        self, opener: urllib.request.OpenerDirector, url: str, params: dict
    ) -> dict:
        """One GET, returning parsed JSON with the prefix stripped.

        Raises GoogleTrendsError on HTTP errors and on HTML pages
        (consent or "unusual traffic") instead of JSON.
        """
        query = urllib.parse.urlencode(params)
        request = urllib.request.Request(
            f"{url}?{query}",
            headers={"User-Agent": USER_AGENT},
            method="GET",
        )
        try:
            with opener.open(request, timeout=30) as resp:
                text = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            raise GoogleTrendsError(
                f"Google Trends request failed with HTTP {exc.code}: {exc.reason}",
                status=exc.code,
            ) from exc
        except urllib.error.URLError as exc:
            raise GoogleTrendsError(
                f"Google Trends request failed: {exc.reason}"
            ) from exc
        if ")]}'" not in text:
            raise GoogleTrendsError(
                "Google Trends returned HTML instead of JSON "
                "(consent page or unusual-traffic block)"
            )
        try:
            return json.loads(_strip_jsonp_prefix(text))
        except (ValueError, json.JSONDecodeError) as exc:
            raise GoogleTrendsError(
                f"Google Trends response did not parse as JSON: {exc}"
            ) from exc

    def _get_json_with_retry(
        self, url: str, params: dict
    ) -> dict:
        """GET with bounded retry on 429: wait, then a fresh session
        (new NID cookie), then try again. Raises a clear error when
        still blocked, naming the datacenter-IP risk."""
        if self._opener is None:
            self._new_session()
        assert self._opener is not None
        last_error: GoogleTrendsError | None = None
        for attempt in range(len(RETRY_DELAYS) + 1):
            try:
                return self._get_json(self._opener, url, params)
            except GoogleTrendsError as exc:
                last_error = exc
                if exc.status != 429:
                    raise
                if attempt >= len(RETRY_DELAYS):
                    break
                wait = RETRY_DELAYS[attempt]
                logger.warning(
                    "Google Trends rate-limited (429); waiting %ss then a "
                    "fresh session (attempt %s/%s)",
                    wait,
                    attempt + 1,
                    len(RETRY_DELAYS),
                )
                self.sleep(wait)
                self._new_session()
        # All retries exhausted on a 429: say so plainly, with the
        # datacenter-IP risk, instead of the bare HTTP error.
        raise GoogleTrendsError(
            "Google Trends rate-limited (429) after retries. Google "
            "rate-limits these endpoints per IP, and datacenter IPs "
            "(including Render's) are commonly blocked. Wait longer, "
            "or move the call to a non-datacenter IP.",
            status=429,
        ) from last_error

    def _explore(self, keywords: list[str]) -> dict:
        """The TIMESERIES widget for a group of up to 5 keywords."""
        req = {
            "comparisonItem": [
                {"keyword": keyword, "geo": GEO, "time": TIMEFRAME}
                for keyword in keywords
            ],
            "category": 0,
            "property": "",
        }
        body = self._get_json_with_retry(
            EXPLORE_URL,
            {"hl": HL, "tz": TZ, "req": json.dumps(req)},
        )
        for widget in body.get("widgets") or []:
            if (widget.get("id") or "").startswith("TIMESERIES"):
                return widget
        raise GoogleTrendsError(
            "Google Trends explore returned no TIMESERIES widget "
            f"for keywords {keywords}"
        )

    def _multiline(self, widget: dict) -> list[dict]:
        """Daily timeline points for the explore widget."""
        body = self._get_json_with_retry(
            MULTILINE_URL,
            {
                "hl": HL,
                "tz": TZ,
                "req": json.dumps(widget["request"]),
                "token": widget["token"],
            },
        )
        default = body.get("default") or {}
        return default.get("timelineData") or []

    def _fetch_group(self, keywords: list[str]) -> dict[str, list[tuple[datetime, float]]]:
        """Daily (date, index) points per keyword for one group.

        Returns {keyword: [(date, index), ...]} with only points in
        the recent window and no partial (incomplete) points.
        """
        widget = self._explore(keywords)
        self.sleep(REQUEST_DELAY)
        points = self._multiline(widget)
        cutoff = self.now - timedelta(days=RECENT_DAYS)
        per_keyword: dict[str, list[tuple[datetime, float]]] = {
            keyword: [] for keyword in keywords
        }
        for point in points:
            if point.get("isPartial"):
                continue
            try:
                timestamp = datetime.fromtimestamp(
                    int(point["time"]), tz=timezone.utc
                )
            except (KeyError, TypeError, ValueError):
                continue
            if timestamp < cutoff:
                continue
            values = point.get("value") or []
            for index, keyword in enumerate(keywords):
                if index >= len(values):
                    break
                try:
                    value = float(values[index])
                except (TypeError, ValueError):
                    continue
                per_keyword[keyword].append((timestamp, value))
        return per_keyword

    def collect(self) -> list[EngineObservation]:
        observations: list[EngineObservation] = []
        group_failures = 0
        last_error: str | None = None
        groups = [
            SEARCH_KEYWORDS[start : start + KEYWORDS_PER_REQUEST]
            for start in range(0, len(SEARCH_KEYWORDS), KEYWORDS_PER_REQUEST)
        ]
        for group_index, group in enumerate(groups):
            if group_index > 0:
                self.sleep(REQUEST_DELAY)
            try:
                per_keyword = self._fetch_group(group)
            except GoogleTrendsError as exc:
                logger.warning(
                    "Google Trends fetch failed for %s: %s", group, exc
                )
                group_failures += 1
                last_error = str(exc)
                continue
            for keyword, daily in per_keyword.items():
                if not daily:
                    continue
                # Bucket daily points by week (Monday) and average.
                weekly: dict[str, list[float]] = {}
                for timestamp, value in daily:
                    key = week_start(timestamp).date().isoformat()
                    weekly.setdefault(key, []).append(value)
                weekly_avg = {
                    key: sum(values) / len(values)
                    for key, values in weekly.items()
                }
                peak = max(weekly_avg.values())
                if peak <= 0:
                    continue
                slug = keyword.replace(" ", "-")
                for week_monday, avg in sorted(weekly_avg.items()):
                    if avg <= 0:
                        # No search interest that week: no signal, so
                        # no observation (a zero-volume observation is
                        # noise, and a week of zeros must not appear).
                        continue
                    observations.append(
                        EngineObservation(
                            id=f"google-trends-{slug}-{week_monday}",
                            attribute=keyword,
                            attribute_type=ATTRIBUTE_TYPES.get(
                                keyword, normalize_attribute(keyword)
                            ),
                            canonical_attribute=keyword,
                            source="Google Trends",
                            source_category="search",
                            timestamp=f"{week_monday}T00:00:00Z",
                            # Per-term heat: weekly average index divided
                            # by the keyword's own hottest weekly
                            # average in the fetched window. 1.0 means
                            # the keyword is at its own recent peak.
                            volume=avg / peak,
                            sentiment=0.0,
                            # No image_url on purpose: persist_observations
                            # writes the freshest observation image per
                            # trend into the cover table, and the covers
                            # are curated photos, not a search chart.
                            article_url=(
                                "https://trends.google.com/trends/explore?q="
                                + urllib.parse.quote(keyword)
                                + "&date=today%201-m"
                            ),
                            article_title=keyword,
                        )
                    )
        if not observations and group_failures == len(groups):
            raise RuntimeError(
                "Google Trends ingest failed: every keyword group failed. "
                f"Last error: {last_error}"
            )
        return observations


def run_ingest(db) -> dict:
    """Run the Google Trends collector: fetch, write observations to
    the DB, recompute scores, and record an IngestionRun."""
    return GoogleTrendsCollector().run_ingest(db)
