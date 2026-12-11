"""Source registry and celebrity/street-style collector tests."""

from __future__ import annotations

import feedparser

from app import config
from app.collectors import celebrity as celebrity_module
from app.collectors.celebrity import CelebrityCollector, is_celebrity_article
from app.collectors.rss import FEEDS
from app.collectors.sources import SOURCE_REGISTRY, sources_for_collector
from app.engine.types import Observation as EngineObservation


def test_registry_ids_are_unique_and_authority_is_bounded():
    ids = [source.id for source in SOURCE_REGISTRY]
    assert len(ids) == len(set(ids))
    assert all(0 < source.authority <= 1 for source in SOURCE_REGISTRY)
    assert all(source.feed_url for source in SOURCE_REGISTRY if source.enabled)


def test_editorial_feeds_come_from_registry():
    registry_feeds = [
        (source.name, source.feed_url) for source in sources_for_collector("rss")
    ]
    assert FEEDS == registry_feeds
    assert len(FEEDS) == 8


def test_hashtag_legend_is_candidate_not_scraped():
    source = next(s for s in SOURCE_REGISTRY if s.id == "hashtag-legend-celebrity")
    assert source.enabled is False
    assert source.feed_url is None
    assert source not in sources_for_collector("celebrity")


def test_celebrity_filter_requires_person_wearing_a_look():
    assert is_celebrity_article(
        "Lisa wore a burgundy leather co-ord", "Five pieces to channel the look."
    )
    assert is_celebrity_article(
        "Best street style from fashion week", "Oxblood coats everywhere."
    )
    assert not is_celebrity_article(
        "The burgundy bags to buy now", "A shopping edit of oxblood leather."
    )
    assert not is_celebrity_article(
        "Why burgundy is trending", "Editors explain the color of the season."
    )


def test_celebrity_collector_caps_article_volume_and_keeps_provenance(monkeypatch):
    class FakeParsed:
        bozo = False
        entries = [
            {
                "title": "Lisa wore burgundy leather with leopard print and plaid",
                "summary": (
                    "The street style look also featured sheer lace, denim, "
                    "stripes, and a maxi skirt."
                ),
                "link": "https://example.com/lisa-burgundy-look",
                "published_parsed": (2026, 12, 9, 12, 0, 0, 0, 0, 0),
                "media_thumbnail": [{"url": "https://example.com/lisa.jpg"}],
            },
            {
                "title": "The burgundy bags to buy now",
                "summary": "A shopping edit, not a celebrity sighting.",
                "link": "https://example.com/burgundy-bags",
                "published_parsed": (2026, 12, 9, 12, 0, 0, 0, 0, 0),
            },
        ]

    monkeypatch.setattr(feedparser, "parse", lambda url: FakeParsed())
    source = sources_for_collector("celebrity")[0]
    observations = CelebrityCollector(sources=[source]).collect()

    assert len(observations) == 4
    assert {obs.canonical_attribute for obs in observations} >= {"oxblood"}
    assert all(obs.source_category == "celebrity" for obs in observations)
    assert all(obs.image_url is None for obs in observations)
    assert all(obs.article_url == "https://example.com/lisa-burgundy-look" for obs in observations)
    assert all(obs.source_id == source.id for obs in observations)
    assert sum(obs.volume for obs in observations) == source.authority


def test_sources_endpoint_and_celebrity_ingest_auth(seeded_client, monkeypatch):
    r = seeded_client.get("/api/sources")
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == len(SOURCE_REGISTRY)
    assert body["enabled_count"] == sum(1 for s in SOURCE_REGISTRY if s.enabled)
    assert any(s["id"] == "hashtag-legend-celebrity" and not s["enabled"] for s in body["sources"])

    monkeypatch.setattr(config, "INGEST_KEY", "test-secret")
    r = seeded_client.post("/api/ingest/celebrity")
    assert r.status_code == 401

    def fake_collect(self):
        return [
            EngineObservation(
                id="celebrity-test-1",
                attribute="burgundy",
                attribute_type="color",
                canonical_attribute="oxblood",
                source="Marie Claire Celebrity RSS",
                source_category="celebrity",
                timestamp="2026-12-09T12:00:00+00:00",
                volume=0.9,
                sentiment=0.0,
                article_url="https://example.com/lisa",
                article_title="Lisa wore burgundy",
                source_id="marie-claire-celebrity-rss",
                extraction_confidence=0.9,
            )
        ]

    monkeypatch.setattr(celebrity_module.CelebrityCollector, "collect", fake_collect)
    r = seeded_client.post(
        "/api/ingest/celebrity", headers={"X-Ingest-Key": "test-secret"}
    )
    assert r.status_code == 200
    assert r.json()["source"] == "celebrity"
    assert r.json()["observations_added"] == 1
