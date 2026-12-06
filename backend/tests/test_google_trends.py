"""Google Trends collector tests: mocked Trends website endpoints.

No real HTTP calls and no API key (there is none). The fake opener
dispatches on the request URL: the homepage returns an empty body
(the NID cookie is not needed in the mock), explore returns a
TIMESERIES widget for the requested keywords, and multiline returns
daily timeline points for those keywords.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

import pytest

from app import config
from app.collectors import google_trends as trends_module
from app.collectors.google_trends import GoogleTrendsCollector
from app.engine.types import Observation as EngineObservation

FIXED_NOW = datetime(2026, 12, 5, 12, 0, 0, tzinfo=timezone.utc)

# Daily search-interest index per keyword, keyed by date.
# Nov 6 is before the 28-day cutoff (Nov 7) and must be filtered out.
# Dec 5 is the current (partial) day and must be skipped.
INDEX_FIXTURES = {
    "oxblood": {
        "2026-11-06": 90,
        "2026-11-16": 40,
        "2026-11-17": 40,
        "2026-11-18": 40,
        "2026-11-19": 40,
        "2026-11-20": 40,
        "2026-11-21": 40,
        "2026-11-22": 40,
        "2026-11-23": 80,
        "2026-11-24": 80,
        "2026-11-25": 80,
        "2026-11-26": 80,
        "2026-11-27": 80,
        "2026-11-28": 80,
        "2026-11-29": 80,
        "2026-11-30": 100,
        "2026-12-01": 100,
        "2026-12-02": 100,
        "2026-12-03": 100,
        "2026-12-04": 100,
        "2026-12-05": 100,
    },
    "denim": {
        "2026-11-06": 60,
        "2026-11-16": 50,
        "2026-11-17": 50,
        "2026-11-18": 50,
        "2026-11-19": 50,
        "2026-11-20": 50,
        "2026-11-21": 50,
        "2026-11-22": 50,
        "2026-11-23": 50,
        "2026-11-24": 50,
        "2026-11-25": 50,
        "2026-11-26": 50,
        "2026-11-27": 50,
        "2026-11-28": 50,
        "2026-11-29": 50,
        "2026-11-30": 25,
        "2026-12-01": 25,
        "2026-12-02": 25,
        "2026-12-03": 25,
        "2026-12-04": 25,
        "2026-12-05": 25,
    },
}


def _timeline_points(keywords: list[str]) -> list[dict]:
    """Daily timeline points for the fixture dates, one value per keyword."""
    points: list[dict] = []
    start = datetime(2026, 11, 6, tzinfo=timezone.utc)
    for offset in range(30):
        day = start + timedelta(days=offset)
        key = day.date().isoformat()
        values = [
            INDEX_FIXTURES.get(keyword, {}).get(key, 0) for keyword in keywords
        ]
        points.append(
            {
                "time": str(int(day.timestamp())),
                "formattedTime": day.strftime("%b %-d, %Y"),
                "formattedAxisTime": day.strftime("%b %-d"),
                "value": values,
                # Dec 5 is the current day: partial, so it must be skipped.
                "isPartial": key == "2026-12-05",
            }
        )
    return points


class _FakeResponse:
    def __init__(self, payload: bytes):
        self._payload = payload

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _FakeOpener:
    """A fake urllib opener dispatching on the Trends URL.

    ``fail_429_times``: raise HTTP 429 for the first N API calls
    (explore and multiline only, never the homepage), then succeed.
    ``fail_group_keyword``: raise HTTP 500 on explore calls whose
    keyword list contains it. ``no_timeseries``: explore returns a
    widget list with no TIMESERIES widget.
    """

    def __init__(
        self,
        fail_429_times: int = 0,
        fail_group_keyword: str | None = None,
        no_timeseries: bool = False,
    ):
        self.calls: list[str] = []
        self.fail_429_times = fail_429_times
        self.fail_group_keyword = fail_group_keyword
        self.no_timeseries = no_timeseries
        self._api_failures = 0

    def open(self, request, timeout=None):
        url = (
            request.full_url
            if isinstance(request, urllib.request.Request)
            else request
        )
        self.calls.append(url)
        parsed = urllib.parse.urlparse(url)
        if "/trends/api/" not in parsed.path:
            # The homepage fetch that seeds the NID cookie.
            return _FakeResponse(b"")
        if self._api_failures < self.fail_429_times:
            self._api_failures += 1
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", None, None)
        params = urllib.parse.parse_qs(parsed.query)
        req = json.loads(params["req"][0])
        keywords = [item["keyword"] for item in req["comparisonItem"]]
        if "/trends/api/explore" in parsed.path:
            if self.fail_group_keyword and self.fail_group_keyword in keywords:
                raise urllib.error.HTTPError(url, 500, "Fake error", None, None)
            if self.no_timeseries:
                widgets: list[dict] = []
            else:
                widgets = [
                    {
                        "id": "TIMESERIES",
                        "title": "Interest over time",
                        "token": "fake-token",
                        "request": {
                            "comparisonItem": req["comparisonItem"],
                            "category": 0,
                            "property": "",
                        },
                        "type": "TIMESERIES",
                    }
                ]
            body = {"widgets": widgets}
            return _FakeResponse((")]}'\n" + json.dumps(body)).encode("utf-8"))
        if "/trends/api/widgetdata/multiline" in parsed.path:
            body = {"default": {"timelineData": _timeline_points(keywords)}}
            return _FakeResponse((")]}'\n" + json.dumps(body)).encode("utf-8"))
        raise AssertionError(f"unexpected URL: {url}")


def _make_collector(monkeypatch, opener, sleep_calls):
    monkeypatch.setattr(
        "urllib.request.build_opener", lambda *args, **kwargs: opener
    )
    return GoogleTrendsCollector(
        now=FIXED_NOW, sleep=lambda seconds: sleep_calls.append(seconds)
    )


def test_collect_builds_weekly_observations(monkeypatch):
    opener = _FakeOpener()
    sleep_calls: list[float] = []
    collector = _make_collector(monkeypatch, opener, sleep_calls)
    observations = collector.collect()

    # Oxblood and denim only; every other keyword has an all-zero
    # series, so its max is 0 and it is skipped. Three weeks each.
    assert len(observations) == 6
    by_id = {o.id: o for o in observations}
    assert set(by_id) == {
        "google-trends-oxblood-2026-11-16",
        "google-trends-oxblood-2026-11-23",
        "google-trends-oxblood-2026-11-30",
        "google-trends-denim-2026-11-16",
        "google-trends-denim-2026-11-23",
        "google-trends-denim-2026-11-30",
    }
    # Volume is per-term heat: weekly average divided by the keyword's
    # own hottest weekly average. Oxblood peaks at 100 in the last
    # week, so 40 -> 0.4, 80 -> 0.8, 100 -> 1.0.
    assert by_id["google-trends-oxblood-2026-11-16"].volume == pytest.approx(0.4)
    assert by_id["google-trends-oxblood-2026-11-23"].volume == pytest.approx(0.8)
    assert by_id["google-trends-oxblood-2026-11-30"].volume == pytest.approx(1.0)
    # Denim peaks at 50, so 50 -> 1.0, 25 -> 0.5.
    assert by_id["google-trends-denim-2026-11-16"].volume == pytest.approx(1.0)
    assert by_id["google-trends-denim-2026-11-23"].volume == pytest.approx(1.0)
    assert by_id["google-trends-denim-2026-11-30"].volume == pytest.approx(0.5)
    ox = by_id["google-trends-oxblood-2026-11-30"]
    assert ox.canonical_attribute == "oxblood"
    assert ox.attribute_type == "color"
    assert ox.source == "Google Trends"
    assert ox.source_category == "search"
    assert ox.timestamp == "2026-11-30T00:00:00Z"
    assert ox.sentiment == 0.0
    # No image URL: a search chart must never overwrite the curated covers.
    assert all(o.image_url is None for o in observations)
    # The observation links back to the live Google Trends chart.
    assert ox.article_url == (
        "https://trends.google.com/trends/explore?q=oxblood&date=today%201-m"
    )
    assert ox.article_title == "oxblood"
    # The Nov 6 point (before the 28-day cutoff) produced no week.
    assert all(not o.id.endswith("2026-11-02") for o in observations)
    # Five explore calls and five multiline calls (5 keywords each),
    # plus one homepage fetch for the NID cookie.
    explore_urls = [u for u in opener.calls if "/trends/api/explore" in u]
    multiline_urls = [u for u in opener.calls if "/widgetdata/multiline" in u]
    assert len(explore_urls) == 5
    assert len(multiline_urls) == 5
    assert all("today+1-m" in u for u in explore_urls)
    # Calls are spaced out (2s between calls, no backoff here).
    assert sleep_calls and all(s == 2.0 for s in sleep_calls)


def test_collect_per_group_failure_continues(monkeypatch):
    # The group containing denim fails with 500; the rest still run.
    opener = _FakeOpener(fail_group_keyword="denim")
    sleep_calls: list[float] = []
    collector = _make_collector(monkeypatch, opener, sleep_calls)
    observations = collector.collect()
    # Denim is gone, oxblood (a different group) is still there.
    assert {o.id for o in observations} == {
        "google-trends-oxblood-2026-11-16",
        "google-trends-oxblood-2026-11-23",
        "google-trends-oxblood-2026-11-30",
    }


def test_collect_no_timeseries_widget_skips_group(monkeypatch):
    opener = _FakeOpener(no_timeseries=True)
    sleep_calls: list[float] = []
    collector = _make_collector(monkeypatch, opener, sleep_calls)
    with pytest.raises(RuntimeError, match="every keyword group failed"):
        collector.collect()


def test_collect_429_retries_with_fresh_session(monkeypatch):
    # The first two API calls 429, then succeed. The run still works.
    opener = _FakeOpener(fail_429_times=2)
    sleep_calls: list[float] = []
    collector = _make_collector(monkeypatch, opener, sleep_calls)
    observations = collector.collect()
    assert len(observations) == 6
    # The backoff waits (20s, then 40s) were used before retrying.
    assert 20.0 in sleep_calls
    assert 40.0 in sleep_calls


def test_collect_all_groups_fail_raises(monkeypatch):
    opener = _FakeOpener(fail_429_times=100)
    sleep_calls: list[float] = []
    collector = _make_collector(monkeypatch, opener, sleep_calls)
    with pytest.raises(RuntimeError, match="every keyword group failed"):
        collector.collect()


def test_ingest_google_trends_requires_key(seeded_client, monkeypatch):
    monkeypatch.setattr(config, "INGEST_KEY", "test-secret")
    r = seeded_client.post("/api/ingest/google-trends")
    assert r.status_code == 401
    r = seeded_client.post(
        "/api/ingest/google-trends", headers={"X-Ingest-Key": "wrong"}
    )
    assert r.status_code == 401


def test_ingest_google_trends_success_with_mocked_collector(
    seeded_client, monkeypatch
):
    monkeypatch.setattr(config, "INGEST_KEY", "test-secret")

    def fake_collect(self):
        return [
            EngineObservation(
                id="trends-test-1",
                attribute="oxblood",
                attribute_type="color",
                canonical_attribute="oxblood",
                source="Google Trends",
                source_category="search",
                timestamp="2026-11-30T00:00:00Z",
                volume=1.0,
                sentiment=0.0,
            )
        ]

    monkeypatch.setattr(
        trends_module.GoogleTrendsCollector, "collect", fake_collect
    )
    r = seeded_client.post(
        "/api/ingest/google-trends", headers={"X-Ingest-Key": "test-secret"}
    )
    assert r.status_code == 200
    body = r.json()
    assert body["source"] == "google_trends"
    assert body["observations_added"] == 1
    assert body["status"] == "success"


def test_ingest_google_trends_unconfigured_returns_503(seeded_client, monkeypatch):
    monkeypatch.setattr(config, "INGEST_KEY", "")
    r = seeded_client.post(
        "/api/ingest/google-trends", headers={"X-Ingest-Key": "anything"}
    )
    assert r.status_code == 503
