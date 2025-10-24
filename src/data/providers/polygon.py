"""
Polygon.io data provider.

Polygon provides high-quality market data with good coverage of pre-market data.
Recommended as the primary provider.

API Docs: https://polygon.io/docs/stocks/getting-started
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


class PolygonProvider(BaseProvider):
    """Polygon.io market data provider."""

    BASE_URL = "https://api.polygon.io"

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        self.session = requests.Session()
        self.session.params = {"apiKey": self.api_key}  # type: ignore

    @retry_with_backoff(max_retries=3)
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict[str, Any]:
        """Make HTTP request to Polygon API."""
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = self.session.get(url, params=params, timeout=10)

            if response.status_code == 429:
                raise RateLimitError("Polygon API rate limit exceeded")
            elif response.status_code != 200:
                raise APIError(
                    f"Polygon API error: {response.status_code}",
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
        Get pre-market gainers from Polygon.

        Note: Polygon's snapshot API provides pre-market data.
        """
        try:
            # Get all tickers snapshot
            endpoint = "/v2/snapshot/locale/us/markets/stocks/tickers"
            data = self._make_request(endpoint)

            if "tickers" not in data:
                logger.warning("No tickers data from Polygon")
                return []

            tickers_data = data["tickers"]

            # Filter and process
            gainers = []
            for ticker_data in tickers_data:
                try:
                    ticker = ticker_data.get("ticker", "")
                    day_data = ticker_data.get("day", {})
                    prev_day = ticker_data.get("prevDay", {})
                    last_quote = ticker_data.get("lastQuote", {})

                    # Check if has pre-market data
                    todaysChange = ticker_data.get("todaysChange", 0)
                    todaysChangePerc = ticker_data.get("todaysChangePerc", 0)

                    # Get current price
                    current_price = last_quote.get("p", 0) or day_data.get("c", 0)
                    volume = day_data.get("v", 0)
                    prev_close = prev_day.get("c", current_price)

                    # Apply filters
                    if current_price < min_price:
                        continue
                    if volume < min_volume:
                        continue
                    if todaysChangePerc < 5.0:  # At least 5% gain
                        continue

                    # Calculate metrics
                    premarket_change = todaysChange
                    premarket_change_pct = todaysChangePerc

                    stock = Stock(
                        ticker=ticker,
                        current_price=current_price,
                        previous_close=prev_close,
                        premarket_change=premarket_change,
                        premarket_change_pct=premarket_change_pct,
                        volume=volume,
                        day_high=day_data.get("h"),
                        day_low=day_data.get("l"),
                        vwap=day_data.get("vw"),
                    )

                    gainers.append(stock)

                except (KeyError, ValueError) as e:
                    logger.debug(f"Error processing ticker data: {e}")
                    continue

            # Sort by pre-market change %
            gainers.sort(key=lambda x: x.premarket_change_pct or 0, reverse=True)

            return gainers[:limit]

        except Exception as e:
            logger.error(f"Error fetching pre-market gainers from Polygon: {e}")
            raise APIError(f"Failed to get gainers: {str(e)}")

    @retry_with_backoff(max_retries=3)
    def get_quote(self, ticker: str) -> Stock:
        """Get real-time quote."""
        try:
            endpoint = f"/v2/snapshot/locale/us/markets/stocks/tickers/{ticker}"
            data = self._make_request(endpoint)

            ticker_data = data.get("ticker", {})
            day_data = ticker_data.get("day", {})
            prev_day = ticker_data.get("prevDay", {})
            last_quote = ticker_data.get("lastQuote", {})

            current_price = last_quote.get("p", 0) or day_data.get("c", 0)
            prev_close = prev_day.get("c", current_price)

            stock = Stock(
                ticker=ticker.upper(),
                current_price=current_price,
                previous_close=prev_close,
                premarket_change=ticker_data.get("todaysChange"),
                premarket_change_pct=ticker_data.get("todaysChangePerc"),
                volume=day_data.get("v", 0),
                day_high=day_data.get("h"),
                day_low=day_data.get("l"),
                vwap=day_data.get("vw"),
            )

            return stock

        except Exception as e:
            logger.error(f"Error fetching quote for {ticker}: {e}")
            raise APIError(f"Failed to get quote: {str(e)}")

    @retry_with_backoff(max_retries=3)
    def get_historical_data(
        self, ticker: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """Get historical daily bars."""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)

            endpoint = f"/v2/aggs/ticker/{ticker}/range/1/day/{start_date.strftime('%Y-%m-%d')}/{end_date.strftime('%Y-%m-%d')}"
            data = self._make_request(endpoint)

            results = data.get("results", [])

            historical = []
            for bar in results:
                historical.append(
                    {
                        "timestamp": datetime.fromtimestamp(bar["t"] / 1000),
                        "open": bar["o"],
                        "high": bar["h"],
                        "low": bar["l"],
                        "close": bar["c"],
                        "volume": bar["v"],
                        "vwap": bar.get("vw"),
                    }
                )

            return historical

        except Exception as e:
            logger.error(f"Error fetching historical data for {ticker}: {e}")
            raise APIError(f"Failed to get historical data: {str(e)}")

    @retry_with_backoff(max_retries=3)
    def get_company_info(self, ticker: str) -> Dict[str, Any]:
        """Get company details."""
        try:
            endpoint = f"/v3/reference/tickers/{ticker}"
            data = self._make_request(endpoint)

            results = data.get("results", {})

            return {
                "company_name": results.get("name"),
                "description": results.get("description"),
                "market_cap": results.get("market_cap"),
                "shares_outstanding": results.get("share_class_shares_outstanding"),
                "sector": results.get("sic_description"),
                "homepage": results.get("homepage_url"),
            }

        except Exception as e:
            logger.warning(f"Could not fetch company info for {ticker}: {e}")
            return {}

    @retry_with_backoff(max_retries=3)
    def get_news(self, ticker: str, limit: int = 10) -> List[NewsItem]:
        """Get news articles for a ticker."""
        try:
            endpoint = "/v2/reference/news"
            params = {"ticker": ticker, "limit": limit}
            data = self._make_request(endpoint, params=params)

            articles = data.get("results", [])

            news_items = []
            for article in articles:
                news_item = NewsItem(
                    title=article.get("title", ""),
                    summary=article.get("description"),
                    source=article.get("publisher", {}).get("name", "Unknown"),
                    url=article.get("article_url"),
                    published_at=datetime.fromisoformat(
                        article.get("published_utc", "").replace("Z", "+00:00")
                    ),
                )
                news_items.append(news_item)

            return news_items

        except Exception as e:
            logger.warning(f"Could not fetch news for {ticker}: {e}")
            return []
