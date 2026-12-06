"""Collectors package: editorial RSS (working), YouTube (working), Google Trends (working), Pinterest (working), eBay (stub)."""

from .base import Collector, persist_observations
from .ebay import EbayCollector
from .google_trends import GoogleTrendsCollector
from .pinterest import PinterestCollector
from .rss import RSSCollector, run_ingest
from .youtube import YouTubeCollector

__all__ = [
    "Collector",
    "persist_observations",
    "RSSCollector",
    "run_ingest",
    "YouTubeCollector",
    "GoogleTrendsCollector",
    "PinterestCollector",
    "EbayCollector",
]
