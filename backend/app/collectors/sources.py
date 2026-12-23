"""Source registry for Bias collectors.

The registry is the single place that describes where observations come
from, which collector owns a source, how much authority it carries, and
whether it is safe to run automatically. It deliberately separates
enabled RSS sources from candidates that still need a permitted feed or
manual review, so a source discovered through editorial reading does not
silently become a scraper.

Authority is a 0-to-1 editorial weight used by article collectors when
turning one sighting into observation volume. It is not a claim that a
publication is objectively correct; it is a transparent prior that can
be tuned as Bias accumulates validation data.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SourceDefinition:
    id: str
    name: str
    homepage_url: str
    feed_url: str | None
    category: str
    collector: str
    authority: float
    cadence: str
    enabled: bool
    access: str
    notes: str
    verified_on: str | None = None

    def public_dict(self) -> dict:
        """JSON-safe public summary for the source registry endpoint."""
        return asdict(self)


SOURCE_REGISTRY: tuple[SourceDefinition, ...] = (
    # Editorial RSS: the original mainstreaming signal.
    SourceDefinition(
        id="vogue-rss",
        name="Vogue",
        homepage_url="https://www.vogue.com",
        feed_url="https://www.vogue.com/feed/rss",
        category="editorial",
        collector="rss",
        authority=1.0,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Main Vogue feed. Some readers are bot-blocked; failures are logged and skipped.",
    ),
    SourceDefinition(
        id="elle-rss",
        name="ELLE",
        homepage_url="https://www.elle.com",
        feed_url="https://www.elle.com/rss/",
        category="editorial",
        collector="rss",
        authority=0.95,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Main ELLE feed.",
    ),
    SourceDefinition(
        id="business-of-fashion-rss",
        name="Business of Fashion",
        homepage_url="https://www.businessoffashion.com",
        feed_url="https://www.businessoffashion.com/feed/",
        category="editorial",
        collector="rss",
        authority=1.0,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Industry authority. Some readers receive HTTP 403; failures are logged and skipped.",
    ),
    SourceDefinition(
        id="wwd-rss",
        name="WWD",
        homepage_url="https://wwd.com",
        feed_url="https://wwd.com/feed/",
        category="editorial",
        collector="rss",
        authority=0.95,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Fashion industry trade publication.",
    ),
    SourceDefinition(
        id="hypebeast-rss",
        name="Hypebeast",
        homepage_url="https://hypebeast.com",
        feed_url="https://hypebeast.com/feed",
        category="editorial",
        collector="rss",
        authority=0.8,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Streetwear and youth-culture editorial.",
        verified_on="2026-11-23",
    ),
    SourceDefinition(
        id="highsnobiety-rss",
        name="Highsnobiety",
        homepage_url="https://www.highsnobiety.com",
        feed_url="https://www.highsnobiety.com/feed/",
        category="editorial",
        collector="rss",
        authority=0.8,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Streetwear and luxury-culture editorial.",
    ),
    SourceDefinition(
        id="the-cut-rss",
        name="The Cut",
        homepage_url="https://www.thecut.com",
        feed_url="https://www.thecut.com/rss/",
        category="editorial",
        collector="rss",
        authority=0.85,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Fashion and culture editorial.",
    ),
    SourceDefinition(
        id="who-what-wear-rss",
        name="Who What Wear",
        homepage_url="https://www.whowhatwear.com",
        feed_url="https://www.whowhatwear.com/rss",
        category="editorial",
        collector="rss",
        authority=0.8,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Shopping-led fashion editorial.",
    ),
    # Celebrity and street style: public RSS only, then a strict
    # celebrity/outfit filter in the collector. General publication
    # feeds are useful here only when the article is actually about a
    # person wearing a look, a red carpet, or street style.
    SourceDefinition(
        id="marie-claire-celebrity-rss",
        name="Marie Claire",
        homepage_url="https://www.marieclaire.com",
        feed_url="https://www.marieclaire.com/rss/",
        category="celebrity",
        collector="celebrity",
        authority=0.9,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="glamour-celebrity-rss",
        name="Glamour",
        homepage_url="https://www.glamour.com",
        feed_url="https://www.glamour.com/feed/rss",
        category="celebrity",
        collector="celebrity",
        authority=0.85,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="cosmopolitan-celebrity-rss",
        name="Cosmopolitan",
        homepage_url="https://www.cosmopolitan.com",
        feed_url="https://www.cosmopolitan.com/rss/",
        category="celebrity",
        collector="celebrity",
        authority=0.75,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="refinery29-celebrity-rss",
        name="Refinery29",
        homepage_url="https://www.refinery29.com",
        feed_url="https://www.refinery29.com/en-us/rss.xml",
        category="celebrity",
        collector="celebrity",
        authority=0.75,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="fashionista-celebrity-rss",
        name="Fashionista",
        homepage_url="https://fashionista.com",
        feed_url="https://fashionista.com/.rss/full/",
        category="celebrity",
        collector="celebrity",
        authority=0.8,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="teen-vogue-celebrity-rss",
        name="Teen Vogue",
        homepage_url="https://www.teenvogue.com",
        feed_url="https://www.teenvogue.com/feed/rss",
        category="celebrity",
        collector="celebrity",
        authority=0.8,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="nylon-celebrity-rss",
        name="Nylon",
        homepage_url="https://www.nylon.com",
        feed_url="https://www.nylon.com/rss",
        category="celebrity",
        collector="celebrity",
        authority=0.7,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Culture feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="dazed-celebrity-rss",
        name="Dazed",
        homepage_url="https://www.dazeddigital.com",
        feed_url="https://www.dazeddigital.com/rss",
        category="celebrity",
        collector="celebrity",
        authority=0.85,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Culture feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="i-d-celebrity-rss",
        name="i-D",
        homepage_url="https://i-d.co",
        feed_url="https://i-d.co/feed/",
        category="celebrity",
        collector="celebrity",
        authority=0.85,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="Culture feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="the-zoe-report-celebrity-rss",
        name="The Zoe Report",
        homepage_url="https://www.thezoereport.com",
        feed_url="https://www.thezoereport.com/rss",
        category="celebrity",
        collector="celebrity",
        authority=0.75,
        cadence="twice-weekly ingest",
        enabled=True,
        access="public RSS",
        notes="General feed filtered to celebrity outfit and street-style articles.",
        verified_on="2026-12-11",
    ),
    # Candidates discovered through editorial reading. Disabled until a
    # permitted feed or API exists; do not scrape around the absence.
    SourceDefinition(
        id="hashtag-legend-celebrity",
        name="Hashtag Legend",
        homepage_url="https://hashtaglegend.com",
        feed_url=None,
        category="celebrity",
        collector="celebrity",
        authority=0.75,
        cadence="manual review",
        enabled=False,
        access="no public RSS found",
        notes=(
            "Useful celebrity outfit coverage, including the Lisa burgundy "
            "leather look. Common RSS paths returned 404 on 2026-12-11, so "
            "this stays disabled until a permitted feed or API is available."
        ),
        verified_on="2026-12-11",
    ),
    SourceDefinition(
        id="elle-celebrity-rss",
        name="ELLE Celebrity",
        homepage_url="https://www.elle.com/celebrity/",
        feed_url="https://www.elle.com/rss/celebrity/",
        category="celebrity",
        collector="celebrity",
        authority=0.95,
        cadence="manual review",
        enabled=False,
        access="public RSS",
        notes="Feed URL resolves but returned zero entries on 2026-12-11.",
        verified_on="2026-12-11",
    ),
    # Pinterest Trends API: the visual-discovery demand signal. Weekly
    # search-interest heat per trend keyword; contributes velocity,
    # breadth, and modest volume. Requires PINTEREST_APP_ID,
    # PINTEREST_APP_SECRET and an initial PINTEREST_REFRESH_TOKEN on
    # Render; the collector rotates and persists the refresh token
    # itself. Observations carry no images by design.
    SourceDefinition(
        id="pinterest-trends-growing",
        name="Pinterest Trends — Rising Searches",
        homepage_url="https://trends.pinterest.com",
        feed_url="https://api.pinterest.com/v5/trends/keywords/us/top/growing",
        category="pinterest",
        collector="pinterest",
        authority=0.7,
        cadence="twice-weekly ingest",
        enabled=True,
        access="Pinterest Trends API (OAuth)",
        notes=(
            "GET /v5/trends/keywords/us/top/growing: trending searches with "
            "high recent growth. Filtered against the trend vocabulary; one "
            "observation per (trend, week) with a per-term 0-1 heat index."
        ),
        verified_on="2026-12-22",
    ),
    SourceDefinition(
        id="pinterest-trends-monthly",
        name="Pinterest Trends — Top Monthly Searches",
        homepage_url="https://trends.pinterest.com",
        feed_url="https://api.pinterest.com/v5/trends/keywords/us/top/monthly",
        category="pinterest",
        collector="pinterest",
        authority=0.7,
        cadence="twice-weekly ingest",
        enabled=True,
        access="Pinterest Trends API (OAuth)",
        notes=(
            "GET /v5/trends/keywords/us/top/monthly: high-volume searches "
            "this month. Merged with the growing-trends call by keyword, so "
            "rising and high-volume terms are both captured."
        ),
        verified_on="2026-12-22",
    ),
)


def sources_for_collector(collector: str, *, enabled_only: bool = True) -> list[SourceDefinition]:
    """Registry entries owned by one collector, in registry order."""
    return [
        source
        for source in SOURCE_REGISTRY
        if source.collector == collector and (source.enabled or not enabled_only)
    ]


def source_by_id(source_id: str) -> SourceDefinition | None:
    return next((source for source in SOURCE_REGISTRY if source.id == source_id), None)
