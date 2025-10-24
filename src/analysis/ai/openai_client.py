"""
OpenAI GPT integration for AI-powered analysis.
"""

from typing import List, Optional
import logging
import openai

from ...core.models import Stock, NewsItem, AIAnalysis, CatalystInfo, CatalystType, Recommendation
from ...core.exceptions import APIError
from ...utils.config import get_config
from ...utils.retry import retry_with_backoff

logger = logging.getLogger(__name__)


class OpenAIAnalyzer:
    """OpenAI GPT-powered stock analysis."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        config = get_config()
        self.api_key = api_key or config.openai_api_key
        self.model = model or config.openai_model

        if self.api_key:
            openai.api_key = self.api_key
            logger.info(f"OpenAI analyzer initialized with model {self.model}")
        else:
            logger.warning("No OpenAI API key provided")

    @retry_with_backoff(max_retries=2)
    def analyze_stock(
        self,
        stock: Stock,
        news_items: List[NewsItem],
        technical_score: Optional[float] = None,
    ) -> AIAnalysis:
        """
        Generate comprehensive AI analysis for a stock.

        Args:
            stock: Stock object
            news_items: List of news articles
            technical_score: Technical analysis score

        Returns:
            AIAnalysis object
        """
        if not self.api_key:
            raise APIError("OpenAI API key not configured")

        try:
            # Build prompt
            prompt = self._build_analysis_prompt(stock, news_items, technical_score)

            # Call OpenAI API
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert quantitative analyst and day trader specializing in pre-market analysis. Provide concise, actionable insights.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=500,
            )

            # Parse response
            content = response.choices[0].message.content

            # Parse structured output
            analysis = self._parse_analysis(content, stock.ticker)

            return analysis

        except Exception as e:
            logger.error(f"OpenAI analysis failed for {stock.ticker}: {e}")
            raise APIError(f"AI analysis failed: {str(e)}")

    def _build_analysis_prompt(
        self,
        stock: Stock,
        news_items: List[NewsItem],
        technical_score: Optional[float],
    ) -> str:
        """Build prompt for AI analysis."""
        news_summary = "\n".join([f"- {item.title}" for item in news_items[:5]])

        prompt = f"""
Analyze {stock.ticker} ({stock.company_name or 'Unknown Company'}) for day trading:

PRICE DATA:
- Current: ${stock.current_price:.2f}
- Pre-market change: {stock.premarket_change_pct:+.2f}%
- Volume: {stock.volume:,}
- Relative Volume: {stock.relative_volume:.2f}x (vs 30-day avg)

TECHNICAL SCORE: {technical_score:.1f}/100 (if provided)

RECENT NEWS:
{news_summary or "No recent news"}

Provide:
1. SUMMARY: 2-3 sentence analysis
2. CATALYST: Primary catalyst type (earnings, FDA, merger, news, technical, etc.)
3. KEY_POINTS: 3 bullet points
4. RISK_FACTORS: 2 main risks
5. RECOMMENDATION: strong_buy, buy, watch, pass, or avoid
6. CONFIDENCE: 0.0-1.0

Format your response clearly with these headers.
"""
        return prompt

    def _parse_analysis(self, content: str, ticker: str) -> AIAnalysis:
        """Parse AI response into structured AIAnalysis."""
        lines = content.split("\n")

        summary = ""
        key_points = []
        risk_factors = []
        recommendation = Recommendation.WATCH
        confidence = 0.7
        catalyst_type = CatalystType.UNKNOWN

        current_section = None

        for line in lines:
            line = line.strip()

            if "SUMMARY:" in line.upper():
                current_section = "summary"
                summary = line.split(":", 1)[1].strip() if ":" in line else ""
            elif "CATALYST:" in line.upper():
                current_section = "catalyst"
                catalyst_text = line.split(":", 1)[1].strip().lower() if ":" in line else ""
                catalyst_type = self._parse_catalyst_type(catalyst_text)
            elif "KEY_POINTS:" in line.upper() or "KEY POINTS:" in line.upper():
                current_section = "key_points"
            elif "RISK" in line.upper():
                current_section = "risk"
            elif "RECOMMENDATION:" in line.upper():
                current_section = "recommendation"
                rec_text = line.split(":", 1)[1].strip().lower() if ":" in line else "watch"
                recommendation = self._parse_recommendation(rec_text)
            elif "CONFIDENCE:" in line.upper():
                try:
                    conf_text = line.split(":", 1)[1].strip() if ":" in line else "0.7"
                    confidence = float(conf_text.replace("%", "").strip()) / 100 if "%" in conf_text else float(conf_text)
                except:
                    confidence = 0.7
            elif line and line.startswith("-"):
                point = line.lstrip("- ").strip()
                if current_section == "key_points":
                    key_points.append(point)
                elif current_section == "risk":
                    risk_factors.append(point)
            elif line and current_section == "summary" and not ":" in line:
                summary += " " + line

        catalyst = CatalystInfo(
            ticker=ticker,
            catalyst_type=catalyst_type,
            description=f"{catalyst_type.value} catalyst identified",
            confidence=confidence,
        )

        return AIAnalysis(
            ticker=ticker,
            summary=summary or "Analysis completed",
            key_points=key_points or ["Analysis in progress"],
            catalyst=catalyst,
            risk_factors=risk_factors or ["General market risk"],
            recommendation=recommendation,
            confidence=confidence,
        )

    def _parse_catalyst_type(self, text: str) -> CatalystType:
        """Parse catalyst type from text."""
        text = text.lower()

        if "earning" in text:
            return CatalystType.EARNINGS
        elif "fda" in text or "approval" in text:
            return CatalystType.FDA_APPROVAL
        elif "merger" in text or "m&a" in text:
            return CatalystType.MERGER
        elif "acquisition" in text:
            return CatalystType.ACQUISITION
        elif "upgrade" in text:
            return CatalystType.ANALYST_UPGRADE
        elif "downgrade" in text:
            return CatalystType.ANALYST_DOWNGRADE
        elif "product" in text:
            return CatalystType.PRODUCT_LAUNCH
        elif "contract" in text:
            return CatalystType.CONTRACT_WIN
        elif "insider" in text and "buy" in text:
            return CatalystType.INSIDER_BUYING
        elif "squeeze" in text or "short" in text:
            return CatalystType.SHORT_SQUEEZE
        elif "breakout" in text or "technical" in text:
            return CatalystType.TECHNICAL_BREAKOUT
        elif "news" in text:
            return CatalystType.NEWS
        else:
            return CatalystType.UNKNOWN

    def _parse_recommendation(self, text: str) -> Recommendation:
        """Parse recommendation from text."""
        text = text.lower()

        if "strong" in text and "buy" in text:
            return Recommendation.STRONG_BUY
        elif "buy" in text:
            return Recommendation.BUY
        elif "watch" in text:
            return Recommendation.WATCH
        elif "avoid" in text:
            return Recommendation.AVOID
        elif "pass" in text:
            return Recommendation.PASS
        else:
            return Recommendation.WATCH
