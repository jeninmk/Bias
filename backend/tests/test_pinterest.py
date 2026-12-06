"""Tests for the Pinterest collector (mocked HTTP, no real Pinterest calls)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone

import pytest

from app.collectors.pinterest import PinterestCollector, run_ingest
from app.engine.types import Observation as EngineObservation

FIXED_NOW = datetime(2026, 12, 5, 12, 0, 0, tzinfo=timezone.utc)

# Weekly time-series points. The date is the END of the week (ISO-8601),
# so each point buckets to the Monday of its week:
# 2026-12-06 -> 2026-11-30, 2026-11-29 -> 2026-11-23,
# 2026-11-22 -> 2026-11-16, 2026-11-15 -> 2026-11-09,
# 2026-11-08 -> 2026-11-02, 2026-10-25 -> 2026-10-19 (older than the
# 28-day cutoff, so it must be excluded).


def _series(points):
    return [{"date": date, "index": index} for date, index in points]


GROWING_RESPONSE = {
    "items": [
        {
            "keyword": "denim outfits",
            "pct_growth_wow": 12.5,
            "time_series": _series(
                [
                    ("2026-12-06T00:00:00Z", 100),
                    ("2026-11-29T00:00:00Z", 60),
                    ("2026-11-22T00:00:00Z", 40),
                    ("2026-11-15T00:00:00Z", 20),
                    ("2026-11-08T00:00:00Z", 10),
                    ("2026-10-25T00:00:00Z", 90),
                ]
            ),
        },
        {
            "keyword": "quiet luxury aesthetic",
            "pct_growth_wow": 8.0,
            "time_series": _series(
                [
                    ("2026-12-06T00:00:00Z", 50),
                    ("2026-11-29T00:00:00Z", 80),
                    ("2026-11-22T00:00:00Z", 30),
                ]
            ),
        },
        {
            "keyword": "barbecue recipes",
            "pct_growth_wow": 5.0,
            "time_series": _series([("2026-12-06T00:00:00Z", 100)]),
        },
    ]
}

MONTHLY_RESPONSE = {
    "items": [
        {
            "keyword": "denim jeans",
            "pct_growth_mom": 15.0,
            "time_series": _series(
                [
                    ("2026-12-06T00:00:00Z", 70),
                    ("2026-11-29T00:00:00Z", 90),
                    ("2026-11-22T00:00:00Z", 50),
                ]
            ),
        },
        {
            "keyword": "leopard print dress",
            "pct_growth_mom": 20.0,
            "time_series": _series(
                [
                    ("2026-12-06T00:00:00Z", 25),
                    ("2026-11-29T00:00:00Z", 100),
                ]
            ),
        },
    ]
}


class _FakeResponse:
    def __init__(self, payload, status=200):
        self._payload = json.dumps(payload).encode("utf-8")
        self.status = status
        self.headers = {"content-type": "application/json"}

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _make_fake_urlopen(handler):
    def fake_urlopen(request, timeout=None):
        response = handler(request.full_url, request.get_method(), request)
        if isinstance(response, Exception):
            raise response
        return response

    return fake_urlopen


def _trends_handler(url, method, request):
    if "/top/growing" in url:
        return _FakeResponse(GROWING_RESPONSE)
    if "/top/monthly" in url:
        return _FakeResponse(MONTHLY_RESPONSE)
    raise AssertionError(f"unexpected URL: {url}")


def _collector(monkeypatch, handler=_trends_handler, **kwargs):
    monkeypatch.setattr(
        urllib.request, "urlopen", _make_fake_urlopen(handler)
    )
    return PinterestCollector(access_token="pina-test", now=FIXED_NOW, **kwargs)


def _by_id(observations):
    return {obs.id: obs for obs in observations}


def test_collect_builds_observations(monkeypatch):
    collector = _collector(monkeypatch)
    observations = collector.collect()
    by_id = _by_id(observations)
    # 5 denim weeks + 3 quiet luxury weeks + 2 leopard print weeks.
    assert len(observations) == 10
    # Denim: "denim outfits" hottest is 100, "denim jeans" hottest is 90;
    # each week takes the MAX heat across the two keywords.
    assert by_id["pinterest-denim-2026-11-30"].volume == pytest.approx(1.0)
    assert by_id["pinterest-denim-2026-11-23"].volume == pytest.approx(1.0)
    assert by_id["pinterest-denim-2026-11-16"].volume == pytest.approx(50 / 90)
    assert by_id["pinterest-denim-2026-11-09"].volume == pytest.approx(0.2)
    assert by_id["pinterest-denim-2026-11-02"].volume == pytest.approx(0.1)
    # Quiet luxury: hottest 80.
    assert by_id["pinterest-quiet-luxury-2026-11-30"].volume == pytest.approx(
        50 / 80
    )
    assert by_id["pinterest-quiet-luxury-2026-11-23"].volume == pytest.approx(1.0)
    assert by_id["pinterest-quiet-luxury-2026-11-16"].volume == pytest.approx(
        30 / 80
    )
    # Leopard print: hottest 100.
    assert by_id["pinterest-leopard-print-2026-11-30"].volume == pytest.approx(
        0.25
    )
    assert by_id["pinterest-leopard-print-2026-11-23"].volume == pytest.approx(
        1.0
    )
    # The old point (2026-10-25) is older than the 28-day cutoff.
    assert "pinterest-denim-2026-10-19" not in by_id
    # The non-fashion keyword produced nothing.
    assert not any("barbecue" in obs.id for obs in observations)
    # Shape: deterministic ids, Pinterest source, no image URL.
    for obs in observations:
        assert obs.source == "Pinterest Trends"
        assert obs.source_category == "pinterest"
        assert obs.image_url is None
        assert obs.sentiment == 0.0
        assert obs.article_title is not None
        assert obs.timestamp.endswith("T00:00:00Z")
    denim = by_id["pinterest-denim-2026-11-30"]
    assert denim.attribute == "denim"
    assert denim.canonical_attribute == "denim"
    assert denim.attribute_type == "fabric"
    assert denim.article_title in ("denim outfits", "denim jeans")


def test_collect_requires_credentials(monkeypatch):
    monkeypatch.delenv("PINTEREST_APP_ID", raising=False)
    monkeypatch.delenv("PINTEREST_APP_SECRET", raising=False)
    monkeypatch.delenv("PINTEREST_REFRESH_TOKEN", raising=False)
    collector = PinterestCollector(now=FIXED_NOW)
    with pytest.raises(RuntimeError, match="not configured"):
        collector.collect()


def test_collect_per_trend_type_failure_continues(monkeypatch):
    def handler(url, method, request):
        if "/top/growing" in url:
            return urllib.error.HTTPError(
                url, 500, "Internal Server Error", {}, None
            )
        if "/top/monthly" in url:
            return _FakeResponse(MONTHLY_RESPONSE)
        raise AssertionError(f"unexpected URL: {url}")

    collector = _collector(monkeypatch, handler=handler)
    observations = collector.collect()
    by_id = _by_id(observations)
    # Only the monthly keywords (denim jeans, leopard print) survived.
    assert len(observations) == 5
    assert by_id["pinterest-denim-2026-11-23"].volume == pytest.approx(1.0)
    assert "pinterest-quiet-luxury-2026-11-23" not in by_id


def test_collect_401_fails_fast(monkeypatch):
    def handler(url, method, request):
        return urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)

    collector = _collector(monkeypatch, handler=handler)
    with pytest.raises(RuntimeError, match="401"):
        collector.collect()


def test_collect_all_trend_calls_fail_raises(monkeypatch):
    def handler(url, method, request):
        return urllib.error.HTTPError(
            url, 500, "Internal Server Error", {}, None
        )

    collector = _collector(monkeypatch, handler=handler)
    with pytest.raises(RuntimeError, match="every trends call failed"):
        collector.collect()


def test_collect_accepts_value_field(monkeypatch):
    """The time_series point value may be ``value`` instead of ``index``."""

    def handler(url, method, request):
        if "/top/growing" in url:
            return _FakeResponse(
                {
                    "items": [
                        {
                            "keyword": "denim outfits",
                            "time_series": [
                                {"date": "2026-12-06T00:00:00Z", "value": 100},
                                {"date": "2026-11-29T00:00:00Z", "value": 50},
                            ],
                        }
                    ]
                }
            )
        if "/top/monthly" in url:
            return _FakeResponse({"items": []})
        raise AssertionError(f"unexpected URL: {url}")

    collector = _collector(monkeypatch, handler=handler)
    by_id = _by_id(collector.collect())
    assert by_id["pinterest-denim-2026-11-30"].volume == pytest.approx(1.0)
    assert by_id["pinterest-denim-2026-11-23"].volume == pytest.approx(0.5)


class _FakeSession:
    """A minimal stand-in for a SQLAlchemy Session (token storage only)."""

    def __init__(self):
        self.merged = []
        self.committed = False
        self._tokens = {}

    def get(self, model, key):
        return self._tokens.get(key)

    def merge(self, obj):
        self.merged.append(obj)
        self._tokens[obj.key] = obj
        return obj

    def commit(self):
        self.committed = True


def test_refresh_token_flow(monkeypatch):
    seen = {}

    def handler(url, method, request):
        if "oauth/token" in url:
            seen["authorization"] = request.get_header("Authorization")
            return _FakeResponse(
                {
                    "access_token": "pina-new-access",
                    "refresh_token": "pinr-new-refresh",
                    "expires_in": 2592000,
                }
            )
        if "/top/growing" in url:
            seen["trends_auth"] = request.get_header("Authorization")
            return _FakeResponse(GROWING_RESPONSE)
        if "/top/monthly" in url:
            return _FakeResponse(MONTHLY_RESPONSE)
        raise AssertionError(f"unexpected URL: {url}")

    monkeypatch.setattr(
        urllib.request, "urlopen", _make_fake_urlopen(handler)
    )
    db = _FakeSession()
    collector = PinterestCollector(
        app_id="app-123",
        app_secret="secret-abc",
        refresh_token="pinr-old-refresh",
        now=FIXED_NOW,
    )
    access_token = collector.ensure_access_token(db)
    assert access_token == "pina-new-access"
    # The token endpoint is called with HTTP Basic auth (app id:secret).
    assert seen["authorization"].startswith("Basic ")
    # The rotated refresh token is persisted to the DB before collecting.
    assert db.committed
    assert len(db.merged) == 1
    assert db.merged[0].key == "pinterest_refresh_token"
    assert db.merged[0].value == "pinr-new-refresh"
    # A later collect() uses the fresh access token as a Bearer token.
    collector.collect()
    assert seen["trends_auth"] == "Bearer pina-new-access"


def test_refresh_token_failure_raises_clear_error(monkeypatch):
    def handler(url, method, request):
        return urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)

    monkeypatch.setattr(
        urllib.request, "urlopen", _make_fake_urlopen(handler)
    )
    db = _FakeSession()
    collector = PinterestCollector(
        app_id="app-123",
        app_secret="secret-abc",
        refresh_token="pinr-dead-refresh",
        now=FIXED_NOW,
    )
    with pytest.raises(RuntimeError, match="Re-authorise"):
        collector.ensure_access_token(db)


def test_run_ingest_module_function(monkeypatch):
    """The module-level run_ingest wires the collector to the base class."""

    class _FakeCollector(PinterestCollector):
        def collect(self):
            # Ten weekly observations: the engine only ranks a trend
            # once it clears the 10-observation bar, so the fake
            # collector provides ten to exercise the full scoring path.
            weeks = [
                "2026-09-28",
                "2026-10-05",
                "2026-10-12",
                "2026-10-19",
                "2026-10-26",
                "2026-11-02",
                "2026-11-09",
                "2026-11-16",
                "2026-11-23",
                "2026-11-30",
            ]
            return [
                EngineObservation(
                    id=f"pinterest-denim-{week}",
                    attribute="denim",
                    attribute_type="fabric",
                    canonical_attribute="denim",
                    source="Pinterest Trends",
                    source_category="pinterest",
                    timestamp=f"{week}T00:00:00Z",
                    volume=1.0,
                    sentiment=0.0,
                )
                for week in weeks
            ]

    monkeypatch.setattr(
        "app.collectors.pinterest.PinterestCollector", _FakeCollector
    )
    # The fake collector needs a token before collect() runs.
    monkeypatch.setattr(
        _FakeCollector, "ensure_access_token", lambda self, db=None: "pina-x"
    )
    from app.db import Base
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    try:
        result = run_ingest(db)
    finally:
        db.close()
    assert result["source"] == "pinterest"
    assert result["observations_added"] == 10
    assert result["status"] == "success"


class _FakeEndpointCollector:
    def run_ingest(self, db):
        return {
            "source": "pinterest",
            "observations_added": 4,
            "status": "success",
        }


def test_ingest_pinterest_requires_key(seeded_client, monkeypatch):
    monkeypatch.setattr("app.main.config.INGEST_KEY", "test-key")
    assert seeded_client.post("/api/ingest/pinterest").status_code == 401
    assert (
        seeded_client.post(
            "/api/ingest/pinterest",
            headers={"X-Ingest-Key": "wrong-key"},
        ).status_code
        == 401
    )


def test_ingest_pinterest_success_with_mocked_collector(
    seeded_client, monkeypatch
):
    monkeypatch.setattr("app.main.config.INGEST_KEY", "test-key")
    monkeypatch.setattr(
        "app.main.PinterestCollector", _FakeEndpointCollector
    )
    resp = seeded_client.post(
        "/api/ingest/pinterest", headers={"X-Ingest-Key": "test-key"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["source"] == "pinterest"
    assert body["observations_added"] == 4
    assert body["status"] == "success"


def test_ingest_pinterest_unconfigured_returns_503(seeded_client, monkeypatch):
    monkeypatch.setattr("app.main.config.INGEST_KEY", None)
    resp = seeded_client.post(
        "/api/ingest/pinterest", headers={"X-Ingest-Key": "test-key"}
    )
    assert resp.status_code == 503
