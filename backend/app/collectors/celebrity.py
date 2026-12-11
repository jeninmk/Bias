"""Celebrity and street-style RSS collector.

This collector reads only public RSS feeds listed in the source
registry. Most enabled sources are general fashion/culture feeds, so an
article must pass a strict celebrity/outfit filter before its trend
matches count. That keeps a shopping roundup or general trend essay in
the editorial signal instead of mislabeling it as a celebrity sighting.

One article can mention several tracked attributes. To stop a single
shopping edit from inflating volume, each article contributes at most
four observations and its total volume is capped at the source's
authority weight. Title matches rank ahead of summary-only matches.

Celebrity observations deliberately carry no image URL. Curated trend
covers must not be overwritten by whichever celebrity photo happened to
arrive most recently. Article URL and title are retained as provenance.
"""

from __future__ import annotations

import hashlib
import logging
import re

import feedparser

from ..engine.normalize import normalize_attribute
from ..engine.types import Observation as EngineObservation
from .base import Collector
from .rss import ATTRIBUTE_TYPES, _clean_text, _entry_timestamp, match_attributes
from .sources import SourceDefinition, sources_for_collector

logger = logging.getLogger(__name__)

MAX_MATCHES_PER_ARTICLE = 4

_STRONG_SIGNALS = (
    "street style",
    "red carpet",
    "best dressed",
    "style moments",
    "wore",
    "photocall",
    "premiere",
    "fashion awards",
    "airport style",
    "off-duty",
    "off duty",
    "gala",
    "co-ord",
    "coord set",
)

_STRONG_PATTERN = re.compile(
    r"\b(?:" + "|".join(re.escape(signal) for signal in _STRONG_SIGNALS) + r")\b",
    re.IGNORECASE,
)

# A named person's outfit/look/wardrobe, e.g. "Lisa's burgundy look"
# or "Zendaya's Dune wardrobe". Generic shopping copy such as "the
# burgundy look to buy" does not qualify.
_NAMED_LOOK_PATTERN = re.compile(
    r"\b[A-Z][\w'’-]+(?:\s+[A-Z][\w'’-]+){0,2}['’]s\b[^.]{0,80}"
    r"\b(?:outfit|look|wardrobe|style)\b"
)

# Commerce roundups are retail/editorial evidence, not celebrity
# sightings, even when the copy says someone will be wearing an item.
_COMMERCE_TITLE_PATTERN = re.compile(
    r"\b(?:gifts?|shop|shopping|buy|sale|deals?|discount|invest|under \$\d+)\b",
    re.IGNORECASE,
)


def _entry_tags(entry: dict) -> str:
    tags = entry.get("tags") or []
    return " ".join(
        str(tag.get("term") or tag.get("label") or "")
        for tag in tags
        if isinstance(tag, dict)
    )


def is_celebrity_article(title: str, summary: str, tags: str = "") -> bool:
    """True when the article framing is a person wearing a look.

    Strong phrases such as street style, red carpet, and wore qualify
    in the title, tags, or summary. A named person's outfit, look,
    wardrobe, or style also qualifies. Generic shopping language does
    not: gift guides and buy-now edits belong to other signals.
    """
    if _COMMERCE_TITLE_PATTERN.search(title):
        return False
    if _STRONG_PATTERN.search(title) or _NAMED_LOOK_PATTERN.search(title):
        return True
    if _STRONG_PATTERN.search(tags):
        return True
    return bool(_STRONG_PATTERN.search(summary))


class CelebrityCollector(Collector):
    source = "celebrity"
    source_category = "celebrity"

    def __init__(self, sources: list[SourceDefinition] | None = None):
        self.sources = sources if sources is not None else sources_for_collector("celebrity")

    def collect(self) -> list[EngineObservation]:
        observations: list[EngineObservation] = []
        for source in self.sources:
            if not source.enabled or not source.feed_url:
                continue
            try:
                parsed = feedparser.parse(source.feed_url)
            except Exception as exc:  # noqa: BLE001 - one bad feed must not kill the run
                logger.warning(
                    "Celebrity RSS feed failed for %s (%s): %s",
                    source.name,
                    source.feed_url,
                    exc,
                )
                continue
            if getattr(parsed, "bozo", False) and not getattr(parsed, "entries", None):
                logger.warning(
                    "Celebrity RSS feed unreadable for %s (%s): %s",
                    source.name,
                    source.feed_url,
                    getattr(parsed, "bozo_exception", "unknown error"),
                )
                continue

            for entry in parsed.entries or []:
                title = _clean_text(entry.get("title"))
                summary = _clean_text(entry.get("summary") or entry.get("description"))
                if not is_celebrity_article(title, summary, _entry_tags(entry)):
                    continue

                title_matches = match_attributes(title)
                all_matches = match_attributes(f"{title} {summary}")
                if not all_matches:
                    continue

                # Title matches first, then summary-only matches. The
                # cap prevents one article from becoming a trend spike.
                ordered = [
                    *title_matches.items(),
                    *[
                        item
                        for item in all_matches.items()
                        if item[0] not in title_matches
                    ],
                ][:MAX_MATCHES_PER_ARTICLE]

                link = entry.get("link", "")
                timestamp = _entry_timestamp(entry)
                volume_each = source.authority / len(ordered)

                for canonical, variant in ordered:
                    digest = hashlib.md5(
                        f"{source.id}|{link}|{canonical}".encode("utf-8")
                    ).hexdigest()[:16]
                    in_title = canonical in title_matches
                    observations.append(
                        EngineObservation(
                            id=f"celebrity-{digest}",
                            attribute=variant,
                            attribute_type=ATTRIBUTE_TYPES.get(
                                canonical, normalize_attribute(canonical)
                            ),
                            canonical_attribute=canonical,
                            source=f"{source.name} Celebrity RSS",
                            source_category="celebrity",
                            timestamp=timestamp.isoformat(),
                            volume=volume_each,
                            sentiment=0.0,
                            image_url=None,
                            article_url=link or None,
                            article_title=title or None,
                            image_source=None,
                            source_id=source.id,
                            extraction_confidence=0.9 if in_title else 0.75,
                        )
                    )
        return observations
