"""
Data aggregator - orchestrates multiple data providers.

Implements fallback logic and data merging from multiple sources.
"""

from typing import List, Dict, Any, Optional
import logging

from .providers import (
    PolygonProvider,
    FinnhubProvider,
    AlphaVantageProvider,
    YahooFinanceProvider,
    NewsAPIProvider,
)
from ..core.models import Stock, NewsItem
from ..core.exceptions import DataProviderError
from ..utils.config import get_config

logger = logging.getLogger(__name__)


class DataAggregator:
    """
    Aggregates data from multiple providers with fallback logic.
    """

    def __init__(self):
        config = get_config()

        # Initialize all providers
        self.providers = []

        # Market data providers (in priority order)
        if config.polygon_api_key:
            self.providers.append(PolygonProvider(config.polygon_api_key))

        if config.finnhub_api_key:
            self.providers.append(FinnhubProvider(config.finnhub_api_key))

        if config.alpha_vantage_api_key:
            self.providers.append(AlphaVantageProvider(config.alpha_vantage_api_key))

        # Always add Yahoo Finance as fallback (no key required)
        self.providers.append(YahooFinanceProvider())

        # News provider
        self.news_provider = None
        if config.news_api_key:
            self.news_provider = NewsAPIProvider(config.news_api_key)

        # Filter available providers
        self.available_providers = [p for p in self.providers if p.is_available()]

        logger.info(
            f"DataAggregator initialized with {len(self.available_providers)} providers"
        )

    def get_pre_market_gainers(
        self, limit: int = 20, min_price: float = 1.0, min_volume: int = 100000
    ) -> List[Stock]:
        """
        Get pre-market gainers, trying providers in order.
        """
        for provider in self.available_providers:
            try:
                logger.info(f"Fetching pre-market gainers from {provider.name}")
                gainers = provider.get_pre_market_gainers(limit, min_price, min_volume)

                if gainers:
                    logger.info(f"Found {len(gainers)} gainers from {provider.name}")
                    # Enrich with company info
                    for stock in gainers:
                        try:
                            info = provider.get_company_info(stock.ticker)
                            stock.company_name = info.get("company_name")
                            stock.sector = info.get("sector")
                            stock.market_cap = info.get("market_cap")
                            stock.float_shares = info.get("float_shares")
                        except Exception as e:
                            logger.debug(f"Could not enrich {stock.ticker}: {e}")

                    return gainers

            except Exception as e:
                logger.warning(f"{provider.name} failed: {e}, trying next provider")
                continue

        logger.error("All providers failed to fetch pre-market gainers")
        raise DataProviderError("Failed to fetch data from all providers")

    def get_quote(self, ticker: str) -> Stock:
        """
        Get quote for a ticker, trying providers in order.
        """
        for provider in self.available_providers:
            try:
                stock = provider.get_quote(ticker)

                # Enrich with additional data
                try:
                    info = provider.get_company_info(ticker)
                    stock.company_name = info.get("company_name")
                    stock.sector = info.get("sector")
                    stock.market_cap = info.get("market_cap")
                except:
                    pass

                return stock

            except Exception as e:
                logger.debug(f"{provider.name} failed for {ticker}: {e}")
                continue

        raise DataProviderError(f"Failed to get quote for {ticker}")

    def get_historical_data(
        self, ticker: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get historical data, trying providers in order.
        """
        for provider in self.available_providers:
            try:
                data = provider.get_historical_data(ticker, days)
                if data:
                    return data
            except Exception as e:
                logger.debug(f"{provider.name} failed for {ticker}: {e}")
                continue

        logger.warning(f"Could not fetch historical data for {ticker}")
        return []

    def get_news(self, ticker: str, limit: int = 10) -> List[NewsItem]:
        """
        Get news articles for a ticker.
        """
        all_news = []

        # Try market data providers first (Polygon, Finnhub)
        for provider in self.available_providers[:2]:  # First 2 providers
            try:
                news = provider.get_news(ticker, limit)
                all_news.extend(news)
            except Exception as e:
                logger.debug(f"Could not get news from {provider.name}: {e}")

        # Try dedicated news provider
        if self.news_provider and self.news_provider.is_available():
            try:
                news = self.news_provider.get_news(ticker, limit)
                all_news.extend(news)
            except Exception as e:
                logger.debug(f"Could not get news from NewsAPI: {e}")

        # Sort by published date and remove duplicates
        unique_news = {}
        for item in all_news:
            if item.url and item.url not in unique_news:
                unique_news[item.url] = item

        sorted_news = sorted(
            unique_news.values(),
            key=lambda x: x.published_at,
            reverse=True
        )

        return sorted_news[:limit]

    def enrich_stock_data(self, stock: Stock) -> Stock:
        """
        Enrich stock data with additional metrics.
        """
        try:
            # Get historical data to calculate metrics
            historical = self.get_historical_data(stock.ticker, days=30)

            if historical and len(historical) > 0:
                # Calculate 30-day average volume
                volumes = [bar["volume"] for bar in historical if bar.get("volume")]
                if volumes:
                    avg_volume = sum(volumes) / len(volumes)
                    stock.avg_volume_30d = int(avg_volume)

                    # Calculate relative volume
                    if stock.volume and avg_volume > 0:
                        stock.relative_volume = stock.volume / avg_volume

                # Get 52-week high/low
                highs = [bar["high"] for bar in historical if bar.get("high")]
                lows = [bar["low"] for bar in historical if bar.get("low")]

                if highs:
                    stock.week_52_high = max(highs)
                if lows:
                    stock.week_52_low = min(lows)

        except Exception as e:
            logger.debug(f"Could not enrich {stock.ticker}: {e}")

        return stock
