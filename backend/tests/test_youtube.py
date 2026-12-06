"""YouTube collector tests: mocked YouTube Data API v3 responses.

No real HTTP calls and no real API key. The fake ``urlopen`` dispatches
on the request URL: search calls return video ids per keyword, videos
calls return snippet + statistics for the requested ids.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import pytest

from app import config
from app.collectors import youtube as youtube_module
from app.collectors.youtube import YouTubeCollector
from app.engine.types import Observation as EngineObservation

FIXED_NOW = datetime(2026, 12, 5, 12, 0, 0, tzinfo=timezone.utc)

# Video fixtures, keyed by video id.
VIDEO_FIXTURES = {
    "vid-ox-1": {
        "id": "vid-ox-1",
        "snippet": {
            "title": "Oxblood leather jacket haul",
            "description": "Trying on oxblood and burgundy pieces for fall",
            "channelTitle": "StyleChannel",
            "publishedAt": "2026-12-01T10:00:00Z",
        },
        "statistics": {"viewCount": "100000"},
    },
    "vid-ox-2": {
        "id": "vid-ox-2",
        "snippet": {
            "title": "Fall trends: polka dots and oxblood",
            "description": "My favorite polka dots outfit with an oxblood bag",
            "channelTitle": "TrendTalk",
            "publishedAt": "2026-12-02T10:00:00Z",
        },
        "statistics": {"viewCount": "1000"},
    },
    "vid-pd-1": {
        "id": "vid-pd-1",
        "snippet": {
            "title": "Polka dots are back",
            "description": "Styling polka dots three ways",
            "channelTitle": "StyleChannel",
            "publishedAt": "2026-12-03T10:00:00Z",
        },
        "statistics": {"viewCount": "50"},
    },
}

# Which video ids each keyword search returns.
SEARCH_RESULTS = {
    "oxblood": ["vid-ox-1", "vid-ox-2"],
    "polka dots": ["vid-pd-1"],
}


class _FakeResponse:
    def __init__(self, payload):
        self._payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _make_fake_urlopen(requests_log, fail_keyword=None, fail_status=500, fail_all=False):
    """A fake urlopen dispatching on the YouTube URL.

    ``fail_keyword``: raise an HTTPError for searches whose query
    contains it. ``fail_all``: raise for every search.
    """

    def fake_urlopen(request, timeout=None):
        url = request.full_url if isinstance(request, urllib.request.Request) else request
        requests_log.append(url)
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        if parsed.path.endswith("/search"):
            query = params.get("q", [""])[0]
            if fail_all or (fail_keyword and fail_keyword in query):
                raise urllib.error.HTTPError(url, fail_status, "Fake error", None, None)
            canonical = query.replace(" fashion", "")
            ids = SEARCH_RESULTS.get(canonical, [])
            return _FakeResponse(
                {"items": [{"id": {"videoId": vid}} for vid in ids]}
            )
        if parsed.path.endswith("/videos"):
            requested = (params.get("id", [""])[0] or "").split(",")
            items = [VIDEO_FIXTURES[vid] for vid in requested if vid in VIDEO_FIXTURES]
            return _FakeResponse({"items": items})
        raise AssertionError(f"unexpected URL: {url}")

    return fake_urlopen


def test_collect_builds_observations(monkeypatch):
    requests_log: list[str] = []
    monkeypatch.setattr(
        "urllib.request.urlopen", _make_fake_urlopen(requests_log)
    )
    collector = YouTubeCollector(api_key="fake-key", now=FIXED_NOW)
    observations = collector.collect()

    # vid-ox-1 matches oxblood; vid-ox-2 matches polka dots and oxblood;
    # vid-pd-1 matches polka dots. Four observations total.
    assert len(observations) == 4
    by_id = {o.id: o for o in observations}
    assert set(by_id) == {
        "youtube-vid-ox-1-oxblood",
        "youtube-vid-ox-2-polka-dots",
        "youtube-vid-ox-2-oxblood",
        "youtube-vid-pd-1-polka-dots",
    }
    ox1 = by_id["youtube-vid-ox-1-oxblood"]
    assert ox1.canonical_attribute == "oxblood"
    assert ox1.attribute_type == "color"
    assert ox1.source_category == "youtube"
    assert ox1.source == "StyleChannel"
    assert ox1.timestamp == "2026-12-01T10:00:00Z"
    assert ox1.sentiment == 0.0
    # Volume is log-scaled views: 100,000 views is about 5.
    assert ox1.volume == pytest.approx(5.0, abs=0.01)
    # 1,000 views is about 3; 50 views is about 1.7.
    assert by_id["youtube-vid-ox-2-oxblood"].volume == pytest.approx(3.0, abs=0.01)
    assert by_id["youtube-vid-pd-1-polka-dots"].volume == pytest.approx(1.71, abs=0.01)
    # No image URL: a thumbnail must never overwrite the curated covers.
    assert all(o.image_url is None for o in observations)
    # The video URL and title ride along on the observation.
    assert ox1.article_url == "https://www.youtube.com/watch?v=vid-ox-1"
    assert ox1.article_title == "Oxblood leather jacket haul"
    # Searches asked for recent videos only, one per keyword.
    search_urls = [u for u in requests_log if "/search" in u]
    assert len(search_urls) == 25
    assert all("publishedAfter=2026-11-07" in u for u in search_urls)
    assert all("fashion" in urllib.parse.unquote(u) for u in search_urls)
    # One videos.list call covered the found ids (batched, 50 per call).
    video_urls = [u for u in requests_log if "/videos" in u]
    assert len(video_urls) == 2


def test_collect_requires_key(monkeypatch):
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="YOUTUBE_API_KEY"):
        YouTubeCollector(api_key="").collect()


def test_collect_per_keyword_failure_continues(monkeypatch):
    requests_log: list[str] = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        _make_fake_urlopen(requests_log, fail_keyword="denim", fail_status=500),
    )
    collector = YouTubeCollector(api_key="fake-key", now=FIXED_NOW)
    observations = collector.collect()
    # The denim search failed but the run still collected the rest.
    assert {o.id for o in observations} == {
        "youtube-vid-ox-1-oxblood",
        "youtube-vid-ox-2-polka-dots",
        "youtube-vid-ox-2-oxblood",
        "youtube-vid-pd-1-polka-dots",
    }


def test_collect_403_fails_fast(monkeypatch):
    requests_log: list[str] = []
    monkeypatch.setattr(
        "urllib.request.urlopen",
        _make_fake_urlopen(requests_log, fail_all=True, fail_status=403),
    )
    collector = YouTubeCollector(api_key="bad-key", now=FIXED_NOW)
    with pytest.raises(RuntimeError, match="403"):
        collector.collect()
    # Failing fast: one search, not 25, so no quota is burned.
    assert len([u for u in requests_log if "/search" in u]) == 1


def test_collect_all_searches_fail_raises(monkeypatch):
    monkeypatch.setattr(
        "urllib.request.urlopen",
        _make_fake_urlopen([], fail_all=True, fail_status=500),
    )
    collector = YouTubeCollector(api_key="fake-key", now=FIXED_NOW)
    with pytest.raises(RuntimeError, match="every keyword search failed"):
        collector.collect()


def test_ingest_youtube_requires_key(seeded_client, monkeypatch):
    monkeypatch.setattr(config, "INGEST_KEY", "test-secret")
    r = seeded_client.post("/api/ingest/youtube")
    assert r.status_code == 401
    r = seeded_client.post("/api/ingest/youtube", headers={"X-Ingest-Key": "wrong"})
    assert r.status_code == 401


def test_ingest_youtube_success_with_mocked_collector(seeded_client, monkeypatch):
    monkeypatch.setattr(config, "INGEST_KEY", "test-secret")

    def fake_collect(self):
        return [
            EngineObservation(
                id="youtube-test-1",
                attribute="polka dots",
                attribute_type="pattern",
                canonical_attribute="polka dots",
                source="StyleChannel",
                source_category="youtube",
                timestamp="2026-12-01T10:00:00Z",
                volume=5.0,
                sentiment=0.0,
            )
        ]

    monkeypatch.setattr(youtube_module.YouTubeCollector, "collect", fake_collect)
    r = seeded_client.post("/api/ingest/youtube", headers={"X-Ingest-Key": "test-secret"})
    assert r.status_code == 200
    body = r.json()
    assert body["source"] == "youtube"
    assert body["observations_added"] == 1
    assert body["status"] == "success"


def test_ingest_youtube_unconfigured_returns_503(seeded_client, monkeypatch):
    monkeypatch.setattr(config, "INGEST_KEY", "")
    r = seeded_client.post(
        "/api/ingest/youtube", headers={"X-Ingest-Key": "anything"}
    )
    assert r.status_code == 503
