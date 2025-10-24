"""
Core data models using Pydantic for validation.

These models represent the domain entities in F0tron.
Pydantic ensures type safety and automatic validation.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field, validator, field_validator


class CatalystType(str, Enum):
    """Types of catalysts that can move a stock."""

    EARNINGS = "earnings"
    FDA_APPROVAL = "fda_approval"
    MERGER = "merger"
    ACQUISITION = "acquisition"
    ANALYST_UPGRADE = "analyst_upgrade"
    ANALYST_DOWNGRADE = "analyst_downgrade"
    PRODUCT_LAUNCH = "product_launch"
    CONTRACT_WIN = "contract_win"
    INSIDER_BUYING = "insider_buying"
    INSIDER_SELLING = "insider_selling"
    SHORT_SQUEEZE = "short_squeeze"
    TECHNICAL_BREAKOUT = "technical_breakout"
    NEWS = "news"
    SOCIAL_MEDIA = "social_media"
    OTHER = "other"
    UNKNOWN = "unknown"


class RiskLevel(str, Enum):
    """Risk assessment levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EXTREME = "extreme"


class Recommendation(str, Enum):
    """Trading recommendations."""

    STRONG_BUY = "strong_buy"
    BUY = "buy"
    WATCH = "watch"
    PASS = "pass"
    AVOID = "avoid"


class Stock(BaseModel):
    """Core stock data model."""

    # Basic identifiers
    ticker: str = Field(..., description="Stock ticker symbol")
    company_name: Optional[str] = Field(None, description="Company name")
    exchange: Optional[str] = Field(None, description="Stock exchange")

    # Price data
    current_price: float = Field(..., gt=0, description="Current stock price")
    previous_close: float = Field(..., gt=0, description="Previous closing price")
    premarket_price: Optional[float] = Field(None, description="Pre-market price")
    premarket_change: Optional[float] = Field(None, description="Pre-market $ change")
    premarket_change_pct: Optional[float] = Field(
        None, description="Pre-market % change"
    )

    # Volume data
    volume: int = Field(..., ge=0, description="Current volume")
    avg_volume_30d: Optional[int] = Field(None, description="30-day average volume")
    relative_volume: Optional[float] = Field(
        None, description="Relative volume vs 30-day avg"
    )
    dollar_volume: Optional[float] = Field(None, description="Dollar volume")

    # Fundamental data
    market_cap: Optional[float] = Field(None, description="Market capitalization")
    float_shares: Optional[float] = Field(None, description="Float shares")
    shares_outstanding: Optional[float] = Field(None, description="Shares outstanding")
    short_interest: Optional[float] = Field(None, description="Short interest %")

    # Technical data
    vwap: Optional[float] = Field(None, description="VWAP")
    day_high: Optional[float] = Field(None, description="Day high")
    day_low: Optional[float] = Field(None, description="Day low")
    week_52_high: Optional[float] = Field(None, description="52-week high")
    week_52_low: Optional[float] = Field(None, description="52-week low")

    # Metadata
    sector: Optional[str] = Field(None, description="Sector")
    industry: Optional[str] = Field(None, description="Industry")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow, description="Data timestamp"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "company_name": "Apple Inc.",
                "current_price": 150.25,
                "previous_close": 148.50,
                "premarket_change_pct": 1.18,
                "volume": 5000000,
            }
        }


class TechnicalIndicators(BaseModel):
    """Technical analysis indicators."""

    ticker: str

    # RSI
    rsi_5: Optional[float] = Field(None, ge=0, le=100)
    rsi_9: Optional[float] = Field(None, ge=0, le=100)
    rsi_14: Optional[float] = Field(None, ge=0, le=100)

    # MACD
    macd: Optional[float] = Field(None)
    macd_signal: Optional[float] = Field(None)
    macd_histogram: Optional[float] = Field(None)

    # Bollinger Bands
    bb_upper: Optional[float] = Field(None)
    bb_middle: Optional[float] = Field(None)
    bb_lower: Optional[float] = Field(None)
    bb_width: Optional[float] = Field(None)

    # Moving Averages
    sma_9: Optional[float] = Field(None)
    sma_20: Optional[float] = Field(None)
    sma_50: Optional[float] = Field(None)
    sma_200: Optional[float] = Field(None)
    ema_9: Optional[float] = Field(None)
    ema_20: Optional[float] = Field(None)

    # Volatility
    atr: Optional[float] = Field(None, description="Average True Range")

    # Volume
    volume_sma_20: Optional[int] = Field(None)

    # Support/Resistance
    support_level: Optional[float] = Field(None)
    resistance_level: Optional[float] = Field(None)

    # Composite scores
    technical_score: Optional[float] = Field(
        None, ge=0, le=100, description="Overall technical score (0-100)"
    )
    momentum_score: Optional[float] = Field(
        None, ge=0, le=100, description="Momentum score"
    )
    trend_score: Optional[float] = Field(None, ge=0, le=100, description="Trend score")


class NewsItem(BaseModel):
    """News article data."""

    title: str
    summary: Optional[str] = None
    source: str
    url: Optional[str] = None
    published_at: datetime
    sentiment: Optional[float] = Field(
        None, ge=-1, le=1, description="Sentiment score (-1 to 1)"
    )
    relevance: Optional[float] = Field(
        None, ge=0, le=1, description="Relevance score (0 to 1)"
    )


class SentimentAnalysis(BaseModel):
    """Sentiment analysis results."""

    ticker: str

    # News sentiment
    news_sentiment: Optional[float] = Field(
        None, ge=-1, le=1, description="Overall news sentiment (-1 to 1)"
    )
    news_count: Optional[int] = Field(None, ge=0, description="Number of news articles")
    news_items: Optional[List[NewsItem]] = Field(default_factory=list)

    # Social sentiment
    social_sentiment: Optional[float] = Field(
        None, ge=-1, le=1, description="Social media sentiment"
    )
    social_mentions: Optional[int] = Field(None, ge=0, description="Social mentions")
    social_buzz: Optional[str] = Field(
        None, description="Social buzz level (low/medium/high)"
    )

    # Combined sentiment
    combined_sentiment: Optional[float] = Field(
        None, ge=-1, le=1, description="Combined sentiment score"
    )


class CatalystInfo(BaseModel):
    """Catalyst identification and analysis."""

    ticker: str
    catalyst_type: CatalystType
    description: str
    confidence: float = Field(
        ..., ge=0, le=1, description="Confidence in catalyst identification"
    )
    impact_score: Optional[float] = Field(
        None, ge=0, le=100, description="Expected impact (0-100)"
    )
    time_sensitivity: Optional[str] = Field(
        None, description="Time sensitivity (immediate/short-term/long-term)"
    )


class AIAnalysis(BaseModel):
    """AI-generated analysis."""

    ticker: str
    summary: str = Field(..., description="AI-generated summary")
    key_points: List[str] = Field(default_factory=list, description="Key points")
    catalyst: Optional[CatalystInfo] = Field(None)
    risk_factors: List[str] = Field(default_factory=list)
    opportunities: List[str] = Field(default_factory=list)
    recommendation: Optional[Recommendation] = Field(None)
    confidence: float = Field(
        ..., ge=0, le=1, description="AI confidence in analysis"
    )


class RankingScore(BaseModel):
    """Ranking score components."""

    ticker: str

    # Individual component scores (0-100)
    premarket_score: float = Field(..., ge=0, le=100)
    volume_score: float = Field(..., ge=0, le=100)
    technical_score: float = Field(..., ge=0, le=100)
    sentiment_score: float = Field(..., ge=0, le=100)
    catalyst_score: float = Field(..., ge=0, le=100)
    liquidity_score: float = Field(..., ge=0, le=100)
    risk_score: float = Field(..., ge=0, le=100)

    # Weighted total score
    total_score: float = Field(..., ge=0, le=100, description="Final weighted score")

    # Ranking
    rank: Optional[int] = Field(None, ge=1, description="Final rank")


class AnalysisResult(BaseModel):
    """Complete analysis result for a stock."""

    # Basic info
    stock: Stock
    technical: Optional[TechnicalIndicators] = None
    sentiment: Optional[SentimentAnalysis] = None
    ai_analysis: Optional[AIAnalysis] = None
    ranking: Optional[RankingScore] = None

    # Final assessment
    risk_level: RiskLevel
    recommendation: Recommendation
    confidence: float = Field(
        ..., ge=0, le=1, description="Overall confidence in analysis"
    )

    # Metadata
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str = Field(default="1.0.0")

    class Config:
        json_schema_extra = {
            "example": {
                "stock": {
                    "ticker": "AAPL",
                    "current_price": 150.25,
                    "premarket_change_pct": 5.2,
                },
                "risk_level": "medium",
                "recommendation": "buy",
                "confidence": 0.85,
            }
        }


class BatchAnalysisResult(BaseModel):
    """Results from analyzing multiple stocks."""

    results: List[AnalysisResult]
    total_analyzed: int
    successful: int
    failed: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    execution_time_seconds: Optional[float] = None

    @field_validator("successful", "failed")
    @classmethod
    def validate_counts(cls, v, info):
        """Ensure counts are consistent."""
        data = info.data
        if "results" in data and "total_analyzed" in data:
            total = data["total_analyzed"]
            if "successful" in data and "failed" in data:
                if data["successful"] + data["failed"] != total:
                    raise ValueError("successful + failed must equal total_analyzed")
        return v
