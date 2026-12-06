"""YouTube collector (WORKING).

Fetches recent fashion videos per tracked trend keyword from the
YouTube Data API v3 and yields one observation per (video, canonical
attribute) match with ``source_category='youtube'``. View counts
become volume, log-scaled so a viral video counts more than an
unwatched one without swamping the engine's other sources.

Which API calls, and why (verified against the YouTube Data API v3
docs, Dec 2026):
- ``search.list`` returns video snippets (title, description, channel,
  publish date) but NO view counts, and it is the expensive call at
  100 quota units. One search per tracked keyword, recent videos only
  (``publishedAfter``, ``order=date``), ``maxResults=10``.
- ``videos.list`` with ``part=snippet,statistics`` returns the view
  counts (``statistics.viewCount``) for up to 50 video ids per call at
  1 quota unit. The search result ids are batched into these calls.
- A video is matched against the same synonym map the RSS collector
  uses, so a title or description mentioning a trend credits that
  trend. The observation timestamp is the video's publish date, so it
  lands in the correct weekly bucket.

Quota per run (25 keywords, classic 10,000 units/day model): 25
search.list calls x 100 units = 2,500 units, plus at most 5
videos.list calls x 1 unit = 5 units, about 2,505 units total, a
quarter of the daily budget. Under the newer split-bucket model the
25 searches use 25 of the 100 daily search calls and the videos.list
calls use a few of the 10,000 general units. Either way a weekly run
fits comfortably.

Volume: ``max(1.0, log10(view_count + 1))``. A video with 100 views
counts about 2, one with 100,000 about 5, one with 10 million about
7. Every matched video counts at least 1, like an editorial article,
and popularity scales the weight without letting one viral video
dominate the volume signal (the engine log-normalizes volumes
against the dataset max as well).

Covers: observations deliberately carry NO image URL. The shared
``persist_observations`` writes the freshest observation image per
trend into the cover table, and the trend covers are curated
high-fashion photos; a video thumbnail must never overwrite them.
The video URL and title are still recorded on the observation.

Access: one API key, read ONLY from the ``YOUTUBE_API_KEY``
environment variable. No real API key exists for this project. Do
not invent one and do not put any key-like value anywhere.
``collect()`` raises a clear error when the key is absent.
"""

from __future__ import annotations

import json
import logging
import math
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from ..engine.normalize import normalize_attribute
from ..engine.types import Observation as EngineObservation
from .base import Collector
from .rss import ATTRIBUTE_TYPES, match_attributes

logger = logging.getLogger(__name__)

API_BASE = "https://www.googleapis.com/youtube/v3"
SEARCH_URL = f"{API_BASE}/search"
VIDEOS_URL = f"{API_BASE}/videos"

# One search per tracked keyword; a search returns at most this many videos.
SEARCH_MAX_RESULTS = 10
# Only videos published in the last N days count, matching the engine's
# 4-week recent window (recency half-life 14 days).
RECENT_DAYS = 28
# videos.list takes up to 50 ids per call.
VIDEO_BATCH_SIZE = 50

# Search queries: the canonical attribute plus "fashion", so results
# stay in the fashion lane (hauls, trend roundups, try-ons) instead of
# drifting into unrelated videos that happen to share a word.
SEARCH_KEYWORDS: list[str] = sorted(ATTRIBUTE_TYPES)


def _search_query(canonical: str) -> str:
    return f"{canonical} fashion"


def _volume_for_views(view_count: int) -> float:
    """Log-scaled volume: at least 1 per video, more for more views."""
    return max(1.0, math.log10(view_count + 1))


class YouTubeAPIError(RuntimeError):
    """An error from the YouTube Data API, with the HTTP status attached."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class YouTubeCollector(Collector):
    source = "youtube"
    source_category = "youtube"

    def __init__(self, api_key: str | None = None, now: datetime | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("YOUTUBE_API_KEY", "")
        self.now = now or datetime.now(timezone.utc)

    def _get(self, url: str, params: dict) -> dict:
        """One GET against the YouTube Data API, returning parsed JSON."""
        query = urllib.parse.urlencode(params)
        req = urllib.request.Request(f"{url}?{query}", method="GET")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise YouTubeAPIError(
                f"YouTube API request failed with HTTP {exc.code}: {exc.reason}",
                status=exc.code,
            ) from exc
        except urllib.error.URLError as exc:
            raise YouTubeAPIError(
                f"YouTube API request failed: {exc.reason}"
            ) from exc

    def _search(self, canonical: str, published_after: str) -> list[str]:
        """Video ids from one keyword search, newest first."""
        body = self._get(
            SEARCH_URL,
            {
                "part": "snippet",
                "type": "video",
                "q": _search_query(canonical),
                "order": "date",
                "publishedAfter": published_after,
                "maxResults": SEARCH_MAX_RESULTS,
                "key": self.api_key,
            },
        )
        ids: list[str] = []
        for item in body.get("items") or []:
            video_id = (item.get("id") or {}).get("videoId")
            if video_id:
                ids.append(video_id)
        return ids

    def _video_details(self, video_ids: list[str]) -> list[dict]:
        """Snippet + statistics for up to 50 videos, in id batches."""
        details: list[dict] = []
        for start in range(0, len(video_ids), VIDEO_BATCH_SIZE):
            batch = video_ids[start : start + VIDEO_BATCH_SIZE]
            body = self._get(
                VIDEOS_URL,
                {
                    "part": "snippet,statistics",
                    "id": ",".join(batch),
                    "key": self.api_key,
                },
            )
            details.extend(body.get("items") or [])
        return details

    def collect(self) -> list[EngineObservation]:
        if not self.api_key:
            raise RuntimeError(
                "YouTube collector is not configured: set the YOUTUBE_API_KEY "
                "environment variable (YouTube Data API v3 key) to enable it."
            )
        published_after = (self.now - timedelta(days=RECENT_DAYS)).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        observations: list[EngineObservation] = []
        search_failures = 0
        last_error: str | None = None
        for canonical in SEARCH_KEYWORDS:
            try:
                video_ids = self._search(canonical, published_after)
            except YouTubeAPIError as exc:
                if exc.status == 403:
                    raise RuntimeError(
                        "YouTube API key rejected (403): the YOUTUBE_API_KEY "
                        "value is invalid or the YouTube Data API v3 is not "
                        "enabled for its project. Failing fast instead of "
                        "burning quota on the remaining keywords."
                    ) from exc
                logger.warning(
                    "YouTube search failed for %s: %s", canonical, exc
                )
                search_failures += 1
                last_error = str(exc)
                continue
            if not video_ids:
                continue
            try:
                details = self._video_details(video_ids)
            except YouTubeAPIError as exc:
                if exc.status == 403:
                    raise RuntimeError(
                        "YouTube API key rejected (403): the YOUTUBE_API_KEY "
                        "value is invalid or the YouTube Data API v3 is not "
                        "enabled for its project."
                    ) from exc
                logger.warning(
                    "YouTube video details failed for %s: %s", canonical, exc
                )
                continue
            for video in details:
                snippet = video.get("snippet") or {}
                title = snippet.get("title") or ""
                description = snippet.get("description") or ""
                published_at = snippet.get("publishedAt")
                if not published_at:
                    continue
                statistics = video.get("statistics") or {}
                try:
                    view_count = int(statistics.get("viewCount") or 0)
                except (TypeError, ValueError):
                    view_count = 0
                matches = match_attributes(f"{title} {description}")
                if not matches:
                    continue
                video_id = video.get("id") or ""
                channel = snippet.get("channelTitle") or "YouTube"
                for matched_canonical, variant in matches.items():
                    slug = matched_canonical.replace(" ", "-")
                    observations.append(
                        EngineObservation(
                            id=f"youtube-{video_id}-{slug}",
                            attribute=variant,
                            attribute_type=ATTRIBUTE_TYPES.get(
                                matched_canonical,
                                normalize_attribute(matched_canonical),
                            ),
                            canonical_attribute=matched_canonical,
                            source=channel,
                            source_category="youtube",
                            timestamp=published_at,
                            volume=_volume_for_views(view_count),
                            sentiment=0.0,
                            # No image_url on purpose: persist_observations
                            # writes the freshest observation image per
                            # trend into the cover table, and the covers
                            # are curated photos, not video thumbnails.
                            article_url=(
                                f"https://www.youtube.com/watch?v={video_id}"
                                if video_id
                                else None
                            ),
                            article_title=title or None,
                        )
                    )
        if not observations and search_failures == len(SEARCH_KEYWORDS):
            raise RuntimeError(
                "YouTube ingest failed: every keyword search failed. "
                f"Last error: {last_error}"
            )
        return observations


def run_ingest(db) -> dict:
    """Run the YouTube collector: fetch, write observations to the DB,
    recompute scores, and record an IngestionRun."""
    return YouTubeCollector().run_ingest(db)
