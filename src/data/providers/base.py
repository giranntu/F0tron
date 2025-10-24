"""
Base provider interface.

All data providers must inherit from this base class and implement
the required methods. This ensures consistency and enables easy
swapping of providers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from ...core.models import Stock, NewsItem
from ...core.exceptions import DataProviderError

logger = logging.getLogger(__name__)


class BaseProvider(ABC):
    """Abstract base class for all data providers."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize provider.

        Args:
            api_key: API key for the provider
        """
        self.api_key = api_key
        self.name = self.__class__.__name__
        logger.info(f"Initialized {self.name}")

    @abstractmethod
    def get_pre_market_gainers(
        self, limit: int = 20, min_price: float = 1.0, min_volume: int = 100000
    ) -> List[Stock]:
        """
        Get top pre-market gainers.

        Args:
            limit: Maximum number of results
            min_price: Minimum stock price
            min_volume: Minimum volume

        Returns:
            List of Stock objects

        Raises:
            DataProviderError: If the request fails
        """
        pass

    @abstractmethod
    def get_quote(self, ticker: str) -> Stock:
        """
        Get real-time quote for a ticker.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Stock object with current data

        Raises:
            DataProviderError: If the request fails
        """
        pass

    @abstractmethod
    def get_historical_data(
        self, ticker: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get historical price data.

        Args:
            ticker: Stock ticker symbol
            days: Number of days of historical data

        Returns:
            List of daily price data

        Raises:
            DataProviderError: If the request fails
        """
        pass

    def get_company_info(self, ticker: str) -> Dict[str, Any]:
        """
        Get company information (optional).

        Args:
            ticker: Stock ticker symbol

        Returns:
            Company information dict

        Raises:
            DataProviderError: If the request fails
        """
        logger.warning(f"{self.name} does not implement get_company_info")
        return {}

    def get_news(
        self, ticker: str, limit: int = 10
    ) -> List[NewsItem]:
        """
        Get news for a ticker (optional).

        Args:
            ticker: Stock ticker symbol
            limit: Maximum number of articles

        Returns:
            List of NewsItem objects

        Raises:
            DataProviderError: If the request fails
        """
        logger.warning(f"{self.name} does not implement get_news")
        return []

    def is_available(self) -> bool:
        """
        Check if the provider is available and configured.

        Returns:
            True if provider is ready to use
        """
        if not self.api_key:
            logger.warning(f"{self.name}: No API key configured")
            return False
        return True

    def __repr__(self) -> str:
        return f"<{self.name} available={self.is_available()}>"
