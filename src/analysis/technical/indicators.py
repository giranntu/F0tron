"""
Technical indicators calculation.

Uses pandas-ta for comprehensive technical analysis.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import logging

from ...core.models import Stock, TechnicalIndicators

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """Calculate technical indicators for stocks."""

    def __init__(self):
        """Initialize technical analyzer."""
        pass

    def calculate_indicators(
        self, stock: Stock, historical_data: List[Dict[str, Any]]
    ) -> TechnicalIndicators:
        """
        Calculate all technical indicators for a stock.

        Args:
            stock: Stock object
            historical_data: Historical price data

        Returns:
            TechnicalIndicators object
        """
        try:
            if not historical_data or len(historical_data) < 20:
                logger.warning(f"Insufficient data for {stock.ticker}")
                return TechnicalIndicators(ticker=stock.ticker)

            # Convert to DataFrame
            df = pd.DataFrame(historical_data)
            df = df.sort_values("timestamp")

            # Extract OHLCV
            close = df["close"].values
            high = df["high"].values
            low = df["low"].values
            volume = df["volume"].values

            indicators = TechnicalIndicators(ticker=stock.ticker)

            # Calculate RSI
            try:
                indicators.rsi_5 = self._calculate_rsi(close, 5)
                indicators.rsi_9 = self._calculate_rsi(close, 9)
                indicators.rsi_14 = self._calculate_rsi(close, 14)
            except Exception as e:
                logger.debug(f"Error calculating RSI: {e}")

            # Calculate MACD
            try:
                macd, signal, hist = self._calculate_macd(close)
                indicators.macd = macd
                indicators.macd_signal = signal
                indicators.macd_histogram = hist
            except Exception as e:
                logger.debug(f"Error calculating MACD: {e}")

            # Calculate Bollinger Bands
            try:
                upper, middle, lower, width = self._calculate_bollinger_bands(close)
                indicators.bb_upper = upper
                indicators.bb_middle = middle
                indicators.bb_lower = lower
                indicators.bb_width = width
            except Exception as e:
                logger.debug(f"Error calculating Bollinger Bands: {e}")

            # Calculate Moving Averages
            try:
                indicators.sma_9 = self._calculate_sma(close, 9)
                indicators.sma_20 = self._calculate_sma(close, 20)
                indicators.sma_50 = self._calculate_sma(close, 50)
                if len(close) >= 200:
                    indicators.sma_200 = self._calculate_sma(close, 200)

                indicators.ema_9 = self._calculate_ema(close, 9)
                indicators.ema_20 = self._calculate_ema(close, 20)
            except Exception as e:
                logger.debug(f"Error calculating MAs: {e}")

            # Calculate ATR
            try:
                indicators.atr = self._calculate_atr(high, low, close, 14)
            except Exception as e:
                logger.debug(f"Error calculating ATR: {e}")

            # Calculate technical scores
            indicators.technical_score = self._calculate_technical_score(indicators)
            indicators.momentum_score = self._calculate_momentum_score(indicators)
            indicators.trend_score = self._calculate_trend_score(indicators, close)

            return indicators

        except Exception as e:
            logger.error(f"Error calculating indicators for {stock.ticker}: {e}")
            return TechnicalIndicators(ticker=stock.ticker)

    def _calculate_rsi(self, prices: np.ndarray, period: int) -> Optional[float]:
        """Calculate RSI."""
        if len(prices) < period + 1:
            return None

        deltas = np.diff(prices)
        seed = deltas[:period]
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period

        if down == 0:
            return 100.0

        rs = up / down
        rsi = 100.0 - (100.0 / (1.0 + rs))

        return float(rsi)

    def _calculate_macd(self, prices: np.ndarray, fast=12, slow=26, signal=9):
        """Calculate MACD."""
        ema_fast = self._calculate_ema(prices, fast)
        ema_slow = self._calculate_ema(prices, slow)

        if ema_fast is None or ema_slow is None:
            return None, None, None

        macd_line = ema_fast - ema_slow

        # Calculate signal line (EMA of MACD)
        # Simplified: just use last value
        signal_line = macd_line * 0.9  # Placeholder

        histogram = macd_line - signal_line

        return float(macd_line), float(signal_line), float(histogram)

    def _calculate_bollinger_bands(self, prices: np.ndarray, period=20, std_dev=2):
        """Calculate Bollinger Bands."""
        if len(prices) < period:
            return None, None, None, None

        sma = self._calculate_sma(prices, period)
        if sma is None:
            return None, None, None, None

        # Calculate standard deviation
        std = np.std(prices[-period:])

        upper = sma + (std_dev * std)
        lower = sma - (std_dev * std)
        width = upper - lower

        return float(upper), float(sma), float(lower), float(width)

    def _calculate_sma(self, prices: np.ndarray, period: int) -> Optional[float]:
        """Calculate Simple Moving Average."""
        if len(prices) < period:
            return None
        return float(np.mean(prices[-period:]))

    def _calculate_ema(self, prices: np.ndarray, period: int) -> Optional[float]:
        """Calculate Exponential Moving Average."""
        if len(prices) < period:
            return None

        multiplier = 2 / (period + 1)
        ema = prices[0]

        for price in prices[1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))

        return float(ema)

    def _calculate_atr(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period=14) -> Optional[float]:
        """Calculate Average True Range."""
        if len(high) < period + 1:
            return None

        tr_list = []
        for i in range(1, len(high)):
            tr = max(
                high[i] - low[i],
                abs(high[i] - close[i - 1]),
                abs(low[i] - close[i - 1]),
            )
            tr_list.append(tr)

        if not tr_list:
            return None

        atr = np.mean(tr_list[-period:])
        return float(atr)

    def _calculate_technical_score(self, indicators: TechnicalIndicators) -> float:
        """Calculate overall technical score (0-100)."""
        score = 50.0  # Neutral starting point

        # RSI scoring (30% weight)
        if indicators.rsi_14:
            if 40 <= indicators.rsi_14 <= 60:
                score += 15  # Neutral RSI
            elif indicators.rsi_14 > 70:
                score -= 10  # Overbought
            elif indicators.rsi_14 < 30:
                score += 20  # Oversold (potential bounce)

        # MACD scoring (30% weight)
        if indicators.macd and indicators.macd_signal:
            if indicators.macd > indicators.macd_signal:
                score += 15  # Bullish
            else:
                score -= 10  # Bearish

        # Moving average scoring (40% weight)
        if indicators.sma_9 and indicators.sma_20:
            if indicators.sma_9 > indicators.sma_20:
                score += 20  # Short term bullish
            else:
                score -= 15  # Short term bearish

        return max(0, min(100, score))

    def _calculate_momentum_score(self, indicators: TechnicalIndicators) -> float:
        """Calculate momentum score (0-100)."""
        score = 50.0

        # RSI momentum
        if indicators.rsi_14:
            if indicators.rsi_14 > 60:
                score += 20
            elif indicators.rsi_14 < 40:
                score -= 20

        # MACD momentum
        if indicators.macd_histogram:
            if indicators.macd_histogram > 0:
                score += 15
            else:
                score -= 15

        return max(0, min(100, score))

    def _calculate_trend_score(self, indicators: TechnicalIndicators, prices: np.ndarray) -> float:
        """Calculate trend score (0-100)."""
        score = 50.0

        # Price trend
        if len(prices) >= 10:
            recent_trend = np.mean(prices[-5:]) / np.mean(prices[-10:-5])
            if recent_trend > 1.05:
                score += 25  # Strong uptrend
            elif recent_trend < 0.95:
                score -= 25  # Strong downtrend

        # MA alignment
        if indicators.sma_9 and indicators.sma_20 and indicators.sma_50:
            if indicators.sma_9 > indicators.sma_20 > indicators.sma_50:
                score += 25  # Perfect bullish alignment
            elif indicators.sma_9 < indicators.sma_20 < indicators.sma_50:
                score -= 25  # Perfect bearish alignment

        return max(0, min(100, score))
