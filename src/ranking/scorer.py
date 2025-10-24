"""
Multi-factor scoring and ranking algorithm.

Implements weighted scoring based on multiple factors.
"""

from typing import List
import logging

from ..core.models import (
    Stock,
    TechnicalIndicators,
    SentimentAnalysis,
    AIAnalysis,
    RankingScore,
    AnalysisResult,
    RiskLevel,
    Recommendation,
)
from ..utils.config import get_yaml_value

logger = logging.getLogger(__name__)


class StockScorer:
    """Calculate composite scores for stocks."""

    def __init__(self):
        # Load weights from config
        self.weights = {
            "premarket_change": get_yaml_value("ranking.weights.premarket_change", 0.20),
            "relative_volume": get_yaml_value("ranking.weights.relative_volume", 0.15),
            "technical_score": get_yaml_value("ranking.weights.technical_score", 0.15),
            "news_sentiment": get_yaml_value("ranking.weights.news_sentiment", 0.15),
            "catalyst_quality": get_yaml_value("ranking.weights.catalyst_quality", 0.15),
            "social_sentiment": get_yaml_value("ranking.weights.social_sentiment", 0.05),
            "liquidity": get_yaml_value("ranking.weights.liquidity", 0.10),
            "risk_adjusted": get_yaml_value("ranking.weights.risk_adjusted", 0.05),
        }

        logger.info(f"StockScorer initialized with weights: {self.weights}")

    def score_stock(
        self,
        stock: Stock,
        technical: TechnicalIndicators,
        sentiment: SentimentAnalysis,
        ai_analysis: AIAnalysis,
    ) -> RankingScore:
        """
        Calculate comprehensive ranking score for a stock.

        Returns score from 0-100 based on multiple factors.
        """
        # Calculate individual component scores
        premarket_score = self._score_premarket_change(stock)
        volume_score = self._score_volume(stock)
        technical_score = technical.technical_score or 50.0
        sentiment_score = self._score_sentiment(sentiment)
        catalyst_score = self._score_catalyst(ai_analysis)
        liquidity_score = self._score_liquidity(stock)
        risk_score = self._score_risk(stock, technical)

        # Calculate weighted total
        total_score = (
            premarket_score * self.weights["premarket_change"]
            + volume_score * self.weights["relative_volume"]
            + technical_score * self.weights["technical_score"]
            + sentiment_score * self.weights["news_sentiment"]
            + catalyst_score * self.weights["catalyst_quality"]
            + liquidity_score * self.weights["liquidity"]
            + risk_score * self.weights["risk_adjusted"]
        ) * 100

        # Ensure score is within bounds
        total_score = max(0, min(100, total_score))

        return RankingScore(
            ticker=stock.ticker,
            premarket_score=premarket_score * 100,
            volume_score=volume_score * 100,
            technical_score=technical_score,
            sentiment_score=sentiment_score * 100,
            catalyst_score=catalyst_score * 100,
            liquidity_score=liquidity_score * 100,
            risk_score=risk_score * 100,
            total_score=total_score,
        )

    def _score_premarket_change(self, stock: Stock) -> float:
        """Score based on pre-market change (0-1)."""
        if not stock.premarket_change_pct:
            return 0.5

        # Normalize to 0-1 scale
        # 5% change = 0.5, 20% change = 1.0, 50%+ change = 1.0
        change = abs(stock.premarket_change_pct)

        if change < 5:
            return 0.3
        elif change < 10:
            return 0.5
        elif change < 20:
            return 0.75
        elif change < 50:
            return 0.9
        else:
            return 1.0

    def _score_volume(self, stock: Stock) -> float:
        """Score based on relative volume (0-1)."""
        if not stock.relative_volume:
            return 0.5

        rv = stock.relative_volume

        # High relative volume is bullish
        if rv < 1.0:
            return 0.3  # Below average
        elif rv < 2.0:
            return 0.6
        elif rv < 5.0:
            return 0.8
        elif rv < 10.0:
            return 0.95
        else:
            return 1.0  # Exceptional volume

    def _score_sentiment(self, sentiment: SentimentAnalysis) -> float:
        """Score based on sentiment (0-1)."""
        if not sentiment or not sentiment.combined_sentiment:
            return 0.5  # Neutral

        # Convert -1 to 1 scale to 0-1 scale
        score = (sentiment.combined_sentiment + 1) / 2
        return max(0, min(1, score))

    def _score_catalyst(self, ai_analysis: AIAnalysis) -> float:
        """Score based on catalyst quality (0-1)."""
        if not ai_analysis or not ai_analysis.catalyst:
            return 0.5

        # Use AI confidence as catalyst quality score
        return ai_analysis.catalyst.confidence

    def _score_liquidity(self, stock: Stock) -> float:
        """Score based on liquidity (0-1)."""
        # Volume and dollar volume indicate liquidity
        volume_score = 0.5

        if stock.volume:
            if stock.volume > 10000000:  # 10M+
                volume_score = 1.0
            elif stock.volume > 5000000:  # 5M+
                volume_score = 0.8
            elif stock.volume > 1000000:  # 1M+
                volume_score = 0.6
            elif stock.volume > 100000:  # 100K+
                volume_score = 0.4
            else:
                volume_score = 0.2

        return volume_score

    def _score_risk(self, stock: Stock, technical: TechnicalIndicators) -> float:
        """Score based on risk assessment (0-1, higher = lower risk)."""
        risk_score = 0.5

        # Lower volatility = lower risk
        if technical and technical.atr:
            # ATR as % of price
            atr_pct = (technical.atr / stock.current_price) * 100

            if atr_pct < 2:
                risk_score = 0.9  # Low volatility
            elif atr_pct < 5:
                risk_score = 0.7
            elif atr_pct < 10:
                risk_score = 0.5
            else:
                risk_score = 0.3  # High volatility

        return risk_score

    def rank_stocks(self, results: List[AnalysisResult]) -> List[AnalysisResult]:
        """
        Rank stocks by total score and assign ranks.

        Args:
            results: List of AnalysisResult objects

        Returns:
            Sorted list with ranks assigned
        """
        # Sort by total score (descending)
        sorted_results = sorted(
            results,
            key=lambda x: x.ranking.total_score if x.ranking else 0,
            reverse=True,
        )

        # Assign ranks
        for i, result in enumerate(sorted_results, 1):
            if result.ranking:
                result.ranking.rank = i

        return sorted_results

    def assess_risk_level(self, stock: Stock, technical: TechnicalIndicators, ranking: RankingScore) -> RiskLevel:
        """Assess overall risk level."""
        # Factors: volatility, price, volume, technical score

        risk_points = 0

        # Price risk (penny stocks = higher risk)
        if stock.current_price < 5:
            risk_points += 2
        elif stock.current_price < 10:
            risk_points += 1

        # Volatility risk
        if technical and technical.atr:
            atr_pct = (technical.atr / stock.current_price) * 100
            if atr_pct > 10:
                risk_points += 2
            elif atr_pct > 5:
                risk_points += 1

        # Volume risk (low volume = higher risk)
        if not stock.relative_volume or stock.relative_volume < 1.0:
            risk_points += 1

        # Technical risk
        if technical.technical_score and technical.technical_score < 40:
            risk_points += 1

        # Classify risk
        if risk_points >= 5:
            return RiskLevel.EXTREME
        elif risk_points >= 3:
            return RiskLevel.HIGH
        elif risk_points >= 1:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW

    def generate_recommendation(
        self, ranking: RankingScore, risk_level: RiskLevel, ai_rec: Recommendation
    ) -> Recommendation:
        """Generate final trading recommendation."""
        # Consider both score and risk

        if ranking.total_score >= 80 and risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]:
            return Recommendation.STRONG_BUY
        elif ranking.total_score >= 70 and risk_level != RiskLevel.EXTREME:
            return Recommendation.BUY
        elif ranking.total_score >= 60:
            return Recommendation.WATCH
        elif ranking.total_score >= 40:
            return Recommendation.PASS
        else:
            return Recommendation.AVOID
