"""
Finnhub data provider.

Finnhub offers good real-time data and news coverage.
Good as a secondary provider.

API Docs: https://finnhub.io/docs/api
"""

import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from .base import BaseProvider
from ...core.models import Stock, NewsItem
from ...core.exceptions import APIError, RateLimitError
from ...utils.retry import retry_with_backoff

logger = logging.getLogger(__name__)


class FinnhubProvider(BaseProvider):
    """Finnhub market data provider."""

    BASE_URL = "https://finnhub.io/api/v1"

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        self.session = requests.Session()
        self.session.headers.update({"X-Finnhub-Token": self.api_key or ""})

    @retry_with_backoff(max_retries=3)
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict[str, Any]:
        """Make HTTP request to Finnhub API."""
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = self.session.get(url, params=params, timeout=10)

            if response.status_code == 429:
                raise RateLimitError("Finnhub API rate limit exceeded")
            elif response.status_code != 200:
                raise APIError(
                    f"Finnhub API error: {response.status_code}",
                    status_code=response.status_code,
                    response=response.text,
                )

            return response.json()

        except requests.RequestException as e:
            raise APIError(f"Request failed: {str(e)}")

    def get_pre_market_gainers(
        self, limit: int = 20, min_price: float = 1.0, min_volume: int = 100000
    ) -> List[Stock]:
        """
        Get pre-market gainers.

        Note: Finnhub doesn't have a dedicated pre-market gainers endpoint.
        We need to fetch multiple quotes or use market screener.
        """
        logger.warning("Finnhub does not have a dedicated pre-market gainers endpoint")
        # Would need to implement screener or fetch popular tickers
        # For now, return empty list
        return []

    @retry_with_backoff(max_retries=3)
    def get_quote(self, ticker: str) -> Stock:
        """Get real-time quote."""
        try:
            endpoint = "/quote"
            params = {"symbol": ticker}
            data = self._make_request(endpoint, params=params)

            current_price = data.get("c", 0)
            prev_close = data.get("pc", current_price)
            change = data.get("d", 0)
            change_pct = data.get("dp", 0)

            stock = Stock(
                ticker=ticker.upper(),
                current_price=current_price,
                previous_close=prev_close,
                premarket_change=change,
                premarket_change_pct=change_pct,
                volume=0,  # Not provided in quote endpoint
                day_high=data.get("h"),
                day_low=data.get("l"),
            )

            return stock

        except Exception as e:
            logger.error(f"Error fetching quote for {ticker}: {e}")
            raise APIError(f"Failed to get quote: {str(e)}")

    @retry_with_backoff(max_retries=3)
    def get_historical_data(
        self, ticker: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """Get historical candles."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)

            endpoint = "/stock/candle"
            params = {
                "symbol": ticker,
                "resolution": "D",  # Daily
                "from": int(start_date.timestamp()),
                "to": int(end_date.timestamp()),
            }
            data = self._make_request(endpoint, params=params)

            if data.get("s") != "ok":
                return []

            historical = []
            for i in range(len(data.get("t", []))):
                historical.append(
                    {
                        "timestamp": datetime.fromtimestamp(data["t"][i]),
                        "open": data["o"][i],
                        "high": data["h"][i],
                        "low": data["l"][i],
                        "close": data["c"][i],
                        "volume": data["v"][i],
                    }
                )

            return historical

        except Exception as e:
            logger.error(f"Error fetching historical data for {ticker}: {e}")
            raise APIError(f"Failed to get historical data: {str(e)}")

    @retry_with_backoff(max_retries=3)
    def get_company_info(self, ticker: str) -> Dict[str, Any]:
        """Get company profile."""
        try:
            endpoint = "/stock/profile2"
            params = {"symbol": ticker}
            data = self._make_request(endpoint, params=params)

            return {
                "company_name": data.get("name"),
                "description": data.get("description"),
                "market_cap": data.get("marketCapitalization"),
                "shares_outstanding": data.get("shareOutstanding"),
                "sector": data.get("finnhubIndustry"),
                "country": data.get("country"),
                "exchange": data.get("exchange"),
                "ipo": data.get("ipo"),
                "homepage": data.get("weburl"),
                "logo": data.get("logo"),
            }

        except Exception as e:
            logger.warning(f"Could not fetch company info for {ticker}: {e}")
            return {}

    @retry_with_backoff(max_retries=3)
    def get_news(self, ticker: str, limit: int = 10) -> List[NewsItem]:
        """Get company news."""
        try:
            # Get news from last 7 days
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)

            endpoint = "/company-news"
            params = {
                "symbol": ticker,
                "from": start_date.strftime("%Y-%m-%d"),
                "to": end_date.strftime("%Y-%m-%d"),
            }
            data = self._make_request(endpoint, params=params)

            news_items = []
            for article in data[:limit]:
                news_item = NewsItem(
                    title=article.get("headline", ""),
                    summary=article.get("summary"),
                    source=article.get("source", "Unknown"),
                    url=article.get("url"),
                    published_at=datetime.fromtimestamp(article.get("datetime", 0)),
                )
                news_items.append(news_item)

            return news_items

        except Exception as e:
            logger.warning(f"Could not fetch news for {ticker}: {e}")
            return []

    @retry_with_backoff(max_retries=3)
    def get_sentiment(self, ticker: str) -> Dict[str, Any]:
        """
        Get news sentiment from Finnhub.

        This is a premium feature but useful for sentiment analysis.
        """
        try:
            endpoint = "/news-sentiment"
            params = {"symbol": ticker}
            data = self._make_request(endpoint, params=params)

            return {
                "sentiment_score": data.get("companyNewsScore"),
                "bullish_percent": data.get("bullishPercent"),
                "bearish_percent": data.get("bearishPercent"),
            }

        except Exception as e:
            logger.debug(f"Could not fetch sentiment for {ticker}: {e}")
            return {}
