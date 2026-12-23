"""Archive (/api/issues) and forecast-accuracy (/api/accuracy) endpoints."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.models import TrendSnapshot


def _open_client_db(tmp_path):
    """Open an ORM session on the same SQLite file the client fixture uses."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)


def _snapshot(canonical: str, day: date, score: int, rank: int, forecast: dict):
    return TrendSnapshot(
        canonical_attribute=canonical,
        attribute_type="pattern",
        trend_score=score,
        rank=rank,
        stage="rising",
        snapshot_date=day,
        computed_at=datetime.now(timezone.utc),
        forecast_json=json.dumps(forecast),
    )


FORECAST = {
    "weeks_to_peak": 3,
    "peak_window_start_weeks": 3,
    "peak_window_end_weeks": 6,
    "estimated_peak_score": 80,
}


def test_issues_returns_snapshot_rankings(seeded_client):
    response = seeded_client.get("/api/issues")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["issues"]) >= 1
    issue = payload["issues"][0]
    ranks = [t["rank"] for t in issue["trends"]]
    assert ranks == sorted(ranks)
    assert ranks[0] == 1
    top = issue["trends"][0]
    assert top["canonical_attribute"]
    assert set(top) >= {"rank", "canonical_attribute", "attribute_type", "trend_score", "stage"}


def test_issues_newest_first(seeded_client):
    response = seeded_client.get("/api/issues")
    dates = [issue["date"] for issue in response.json()["issues"]]
    assert dates == sorted(dates, reverse=True)


def test_accuracy_counts_hits_and_misses(empty_client, tmp_path):
    """Controlled history: one trend peaking inside its predicted
    window (hit), one peaking after it (miss), peak-date snapshots
    excluded."""
    Session = _open_client_db(tmp_path)
    db = Session()
    try:
        peak = date(2026, 11, 29)
        rows = [
            # polka dots: peaks 4 weeks after the first forecast; both
            # pre-peak snapshots' windows (3-6 weeks) contain it.
            _snapshot("polka dots", date(2026, 11, 1), 50, 2, FORECAST),
            _snapshot("polka dots", date(2026, 11, 8), 60, 2, FORECAST),
            _snapshot("polka dots", peak, 80, 1, FORECAST),
            # plaid: window closes at 2 weeks but the peak lands at
            # week 4 — a miss.
            _snapshot(
                "plaid",
                date(2026, 11, 1),
                40,
                5,
                {"weeks_to_peak": 2, "peak_window_start_weeks": 1, "peak_window_end_weeks": 2},
            ),
            _snapshot("plaid", peak, 70, 2, FORECAST),
        ]
        for row in rows:
            db.add(row)
        db.commit()

        response = empty_client.get("/api/accuracy")
        assert response.status_code == 200
        payload = response.json()
        assert payload["trends_tracked"] == 2
        assert payload["forecasts_evaluated"] == 3
        assert payload["within_window"] == 2
        assert payload["accuracy_pct"] == 66.7
        assert payload["tracked_since"] == "2026-11-01"
    finally:
        db.close()


def test_accuracy_handles_empty_history(empty_client):
    response = empty_client.get("/api/accuracy")
    assert response.status_code == 200
    payload = response.json()
    assert payload["trends_tracked"] == 0
    assert payload["forecasts_evaluated"] == 0
    assert payload["accuracy_pct"] is None
    assert payload["note"]


def test_accuracy_ignores_unparseable_forecast(empty_client, tmp_path):
    Session = _open_client_db(tmp_path)
    db = Session()
    try:
        db.add(
            TrendSnapshot(
                canonical_attribute="plaid",
                attribute_type="pattern",
                trend_score=10,
                rank=1,
                stage="dead",
                snapshot_date=date(2026, 11, 1),
                computed_at=datetime.now(timezone.utc),
                forecast_json="{not json",
            )
        )
        db.commit()
        payload = empty_client.get("/api/accuracy").json()
        assert payload["forecasts_evaluated"] == 0
        assert payload["trends_tracked"] == 1
    finally:
        db.close()


def test_accuracy_ignores_rows_without_forecast(empty_client, tmp_path):
    """Snapshots written before forecast tracking (null forecast_json)
    carry no prediction, so they are not tracked for accuracy at all."""
    Session = _open_client_db(tmp_path)
    db = Session()
    try:
        db.add(
            TrendSnapshot(
                canonical_attribute="oxblood",
                attribute_type="color",
                trend_score=55,
                rank=3,
                stage="rising",
                snapshot_date=date(2026, 10, 1),
                computed_at=datetime.now(timezone.utc),
                forecast_json=None,
            )
        )
        db.commit()
        payload = empty_client.get("/api/accuracy").json()
        assert payload["trends_tracked"] == 0
        assert payload["forecasts_evaluated"] == 0
    finally:
        db.close()
