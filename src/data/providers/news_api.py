"""
NewsAPI provider for market news.

API Docs: https://newsapi.org/docs
"""

import requests
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from .base import BaseProvider
from ...core.models import NewsItem
from ...core.exceptions import APIError, RateLimitError
from ...utils.retry import retry_with_backoff

logger = logging.getLogger(__name__)


class NewsAPIProvider(BaseProvider):
    """NewsAPI provider for news articles."""

    BASE_URL = "https://newsapi.org/v2"

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        self.session = requests.Session()
        self.session.headers.update({"X-Api-Key": self.api_key or ""})

    @retry_with_backoff(max_retries=3)
    def get_news(self, ticker: str, limit: int = 10) -> List[NewsItem]:
        """Get news articles for a stock ticker."""
        try:
            # Search for company name or ticker
            endpoint = f"{self.BASE_URL}/everything"

            # Search for last 24 hours
            from_date = datetime.now() - timedelta(hours=24)

            params = {
                "q": f"{ticker} stock",
                "language": "en",
                "sortBy": "publishedAt",
                "from": from_date.isoformat(),
                "pageSize": limit,
            }

            response = self.session.get(endpoint, params=params, timeout=10)

            if response.status_code == 429:
                raise RateLimitError("NewsAPI rate limit exceeded")
            elif response.status_code != 200:
                raise APIError(
                    f"NewsAPI error: {response.status_code}",
                    status_code=response.status_code,
                )

            data = response.json()
            articles = data.get("articles", [])

            news_items = []
            for article in articles:
                try:
                    published_at = datetime.fromisoformat(
                        article.get("publishedAt", "").replace("Z", "+00:00")
                    )
                except:
                    published_at = datetime.now()

                news_item = NewsItem(
                    title=article.get("title", ""),
                    summary=article.get("description"),
                    source=article.get("source", {}).get("name", "Unknown"),
                    url=article.get("url"),
                    published_at=published_at,
                )
                news_items.append(news_item)

            return news_items

        except Exception as e:
            logger.warning(f"Could not fetch news for {ticker}: {e}")
            return []

    def get_pre_market_gainers(self, limit: int = 20, min_price: float = 1.0, min_volume: int = 100000) -> List:
        """Not implemented for news provider."""
        return []

    def get_quote(self, ticker: str):
        """Not implemented for news provider."""
        raise NotImplementedError()

    def get_historical_data(self, ticker: str, days: int = 30) -> List:
        """Not implemented for news provider."""
        return []
