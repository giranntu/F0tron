"""
Yahoo Finance data provider.

Free, reliable provider for basic market data.
Good as a fallback option.
"""

import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from .base import BaseProvider
from ...core.models import Stock
from ...core.exceptions import APIError
from ...utils.retry import retry_with_backoff

logger = logging.getLogger(__name__)


class YahooFinanceProvider(BaseProvider):
    """Yahoo Finance data provider (via yfinance/direct API)."""

    def __init__(self, api_key: Optional[str] = None):
        # Yahoo Finance doesn't require API key for basic usage
        super().__init__(api_key)
        self.session = requests.Session()

    def get_pre_market_gainers(
        self, limit: int = 20, min_price: float = 1.0, min_volume: int = 100000
    ) -> List[Stock]:
        """
        Get pre-market gainers using Yahoo Finance screener.
        """
        logger.info("Yahoo Finance screener for gainers (using yfinance library recommended)")
        # Yahoo doesn't have easy API for this, would need yfinance library
        # or web scraping. Return empty for now.
        return []

    @retry_with_backoff(max_retries=3)
    def get_quote(self, ticker: str) -> Stock:
        """Get quote via Yahoo Finance API."""
        try:
            # Using Yahoo Finance v8 API (undocumented but stable)
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
            params = {"interval": "1m", "range": "1d"}

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            result = data["chart"]["result"][0]
            meta = result["meta"]

            current_price = meta.get("regularMarketPrice", 0)
            prev_close = meta.get("previousClose", current_price)

            stock = Stock(
                ticker=ticker.upper(),
                current_price=current_price,
                previous_close=prev_close,
                volume=meta.get("regularMarketVolume", 0),
                day_high=meta.get("regularMarketDayHigh"),
                day_low=meta.get("regularMarketDayLow"),
            )

            return stock

        except Exception as e:
            logger.error(f"Error fetching quote for {ticker}: {e}")
            raise APIError(f"Failed to get quote: {str(e)}")

    def get_historical_data(
        self, ticker: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """Get historical data."""
        try:
            end_date = int(datetime.now().timestamp())
            start_date = int((datetime.now() - timedelta(days=days)).timestamp())

            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
            params = {
                "period1": start_date,
                "period2": end_date,
                "interval": "1d",
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            result = data["chart"]["result"][0]
            timestamps = result["timestamp"]
            quotes = result["indicators"]["quote"][0]

            historical = []
            for i in range(len(timestamps)):
                historical.append({
                    "timestamp": datetime.fromtimestamp(timestamps[i]),
                    "open": quotes["open"][i],
                    "high": quotes["high"][i],
                    "low": quotes["low"][i],
                    "close": quotes["close"][i],
                    "volume": quotes["volume"][i],
                })

            return historical

        except Exception as e:
            logger.error(f"Error fetching historical data for {ticker}: {e}")
            return []
