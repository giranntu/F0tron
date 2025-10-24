"""
Alpha Vantage data provider.

Free tier available, good for basic market data.
"""

import requests
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from .base import BaseProvider
from ...core.models import Stock, NewsItem
from ...core.exceptions import APIError, RateLimitError
from ...utils.retry import retry_with_backoff

logger = logging.getLogger(__name__)


class AlphaVantageProvider(BaseProvider):
    """Alpha Vantage market data provider."""

    BASE_URL = "https://www.alphavantage.co/query"

    @retry_with_backoff(max_retries=3)
    def _make_request(self, params: Dict) -> Dict[str, Any]:
        """Make HTTP request to Alpha Vantage API."""
        params["apikey"] = self.api_key

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Check for API limits
            if "Note" in data:
                raise RateLimitError("Alpha Vantage API rate limit exceeded")
            if "Error Message" in data:
                raise APIError(f"Alpha Vantage error: {data['Error Message']}")

            return data

        except requests.RequestException as e:
            raise APIError(f"Request failed: {str(e)}")

    def get_pre_market_gainers(
        self, limit: int = 20, min_price: float = 1.0, min_volume: int = 100000
    ) -> List[Stock]:
        """Alpha Vantage doesn't provide screener endpoint."""
        logger.warning("Alpha Vantage does not support market screener")
        return []

    @retry_with_backoff(max_retries=3)
    def get_quote(self, ticker: str) -> Stock:
        """Get global quote."""
        try:
            params = {"function": "GLOBAL_QUOTE", "symbol": ticker}
            data = self._make_request(params)

            quote = data.get("Global Quote", {})

            current_price = float(quote.get("05. price", 0))
            prev_close = float(quote.get("08. previous close", current_price))
            volume = int(quote.get("06. volume", 0))

            stock = Stock(
                ticker=ticker.upper(),
                current_price=current_price,
                previous_close=prev_close,
                volume=volume,
                day_high=float(quote.get("03. high", 0)),
                day_low=float(quote.get("04. low", 0)),
            )

            return stock

        except Exception as e:
            logger.error(f"Error fetching quote for {ticker}: {e}")
            raise APIError(f"Failed to get quote: {str(e)}")

    def get_historical_data(
        self, ticker: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """Get daily time series."""
        try:
            params = {"function": "TIME_SERIES_DAILY", "symbol": ticker, "outputsize": "compact"}
            data = self._make_request(params)

            time_series = data.get("Time Series (Daily)", {})

            historical = []
            for date_str, values in sorted(time_series.items())[:days]:
                historical.append({
                    "timestamp": datetime.strptime(date_str, "%Y-%m-%d"),
                    "open": float(values["1. open"]),
                    "high": float(values["2. high"]),
                    "low": float(values["3. low"]),
                    "close": float(values["4. close"]),
                    "volume": int(values["5. volume"]),
                })

            return historical

        except Exception as e:
            logger.error(f"Error fetching historical data for {ticker}: {e}")
            return []
