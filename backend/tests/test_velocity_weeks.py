"""Regression tests for the complete-week velocity anchor and the
minimum-evidence ranking bar.

Background: the first live RSS ingest (2026-11-23) recomputed scores
on a Monday, when the freshest week in the data was the current week
with only a day of observations. Velocity compared that partial week
against the previous full week, so every seed trend read as -100%
velocity and crashed to "declining", while 1-3 observation trends
(denim, navy, stripes) topped the ranking. These tests pin the fix:
velocity uses the latest COMPLETE week, and a trend needs at least
MIN_OBSERVATIONS_TO_RANK observations to appear in the ranking.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.engine import score_trends
from app.engine.score import MIN_OBSERVATIONS_TO_RANK, parse_timestamp
from app.engine.types import Observation

SEED_PATH = Path(__file__).resolve().parent.parent.parent / "src" / "data" / "seed-observations.json"


def make_obs(
    canonical: str,
    day: str,
    volume: float,
    count: int = 1,
    source_category: str = "tiktok",
) -> list[Observation]:
    """``count`` observations for one trend on one day."""
    return [
        Observation(
            id=f"{canonical}-{day}-{i}",
            attribute=canonical,
            attribute_type="pattern",
            canonical_attribute=canonical,
            source="Test",
            source_category=source_category,
            timestamp=f"{day}T12:00:00.000Z",
            volume=volume,
            sentiment=0.0,
            price=None,
        )
        for i in range(count)
    ]


def test_velocity_uses_latest_complete_week_not_partial_current_week():
    """A run on Monday 2026-11-23 must compare the Nov 16 week (200)
    with the Nov 9 week (100) — not the partial Nov 23 week (2)."""
    obs = [
        *make_obs("test dots", "2026-11-09", 20, count=5),
        *make_obs("test dots", "2026-11-16", 40, count=5),
        *make_obs("test dots", "2026-11-23", 2, count=1),
    ]
    as_of = parse_timestamp("2026-11-23T12:00:00.000Z")
    scored = score_trends(obs, as_of, now=as_of)
    assert len(scored) == 1
    trend = scored[0]
    assert trend.latest_week_volume == 200
    assert trend.previous_week_volume == 100
    assert trend.velocity_rate == pytest.approx(1.0)
    assert trend.stage == "rising"


def test_trend_below_minimum_observations_is_not_ranked():
    """A 3-observation trend stays out of the ranking; a 10-observation
    trend (the boundary) ranks normally."""
    obs = [
        *make_obs("tiny trend", "2026-11-16", 1, count=3),
        *make_obs("solid trend", "2026-11-09", 10, count=5),
        *make_obs("solid trend", "2026-11-16", 10, count=5),
    ]
    as_of = parse_timestamp("2026-11-23T12:00:00.000Z")
    scored = score_trends(obs, as_of, now=as_of)
    names = {t.canonical_attribute for t in scored}
    assert "tiny trend" not in names
    assert "solid trend" in names
    assert MIN_OBSERVATIONS_TO_RANK == 10


def test_anchor_does_not_shift_for_old_data():
    """Scoring the fixed seed data with a far-future ``now`` must give
    the same polka-dots score: the anchor is capped at the freshest
    week in the data, so old data never shifts."""
    raw = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    obs = [
        Observation(
            id=o["id"],
            attribute=o["attribute"],
            attribute_type=o["attributeType"],
            canonical_attribute=o["canonicalAttribute"],
            source=o["source"],
            source_category=o["sourceCategory"],
            timestamp=o["timestamp"],
            volume=o["volume"],
            sentiment=o["sentiment"],
            price=None,
        )
        for o in raw
    ]
    as_of = max(parse_timestamp(o.timestamp) for o in obs)
    scored = score_trends(obs, as_of, now=parse_timestamp("2027-01-15T12:00:00.000Z"))
    by_name = {t.canonical_attribute: t for t in scored}
    assert len(scored) == 12
    assert by_name["polka dots"].score.trend_score == pytest.approx(72, abs=1)
    assert by_name["polka dots"].stage == "emerging"
