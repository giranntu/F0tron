"""Data acquisition and aggregation layer."""

from .providers.base import BaseProvider
from .aggregator import DataAggregator

__all__ = ["BaseProvider", "DataAggregator"]
