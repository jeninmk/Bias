"""Collectors package: editorial RSS, celebrity RSS, YouTube, Google Trends, Pinterest, and eBay stub."""

from .base import Collector, persist_observations
from .celebrity import CelebrityCollector
from .ebay import EbayCollector
from .google_trends import GoogleTrendsCollector
from .pinterest import PinterestCollector
from .rss import RSSCollector, run_ingest
from .sources import SOURCE_REGISTRY, SourceDefinition, sources_for_collector
from .youtube import YouTubeCollector

__all__ = [
    "Collector",
    "persist_observations",
    "RSSCollector",
    "CelebrityCollector",
    "run_ingest",
    "YouTubeCollector",
    "GoogleTrendsCollector",
    "PinterestCollector",
    "EbayCollector",
    "SOURCE_REGISTRY",
    "SourceDefinition",
    "sources_for_collector",
]
