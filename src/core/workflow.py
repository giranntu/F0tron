"""
Main workflow orchestrator.

Coordinates the entire F0tron analysis pipeline.
"""

from typing import List, Optional
import logging
from datetime import datetime
import time

from .models import (
    Stock,
    AnalysisResult,
    BatchAnalysisResult,
    SentimentAnalysis,
    RiskLevel,
)
from .exceptions import F0tronError
from ..data.aggregator import DataAggregator
from ..analysis.technical.indicators import TechnicalAnalyzer
from ..analysis.ai.openai_client import OpenAIAnalyzer
from ..ranking.scorer import StockScorer
from ..output.google_sheets import GoogleSheetsExporter
from ..utils.config import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class F0tronWorkflow:
    """
    Main workflow orchestrator for F0tron.

    Coordinates data fetching, analysis, ranking, and output.
    """

    def __init__(self):
        """Initialize workflow components."""
        logger.info("Initializing F0tron workflow...")

        self.config = get_config()

        # Initialize components
        self.data_aggregator = DataAggregator()
        self.technical_analyzer = TechnicalAnalyzer()
        self.stock_scorer = StockScorer()

        # AI analyzer (optional)
        self.ai_analyzer = None
        if self.config.openai_api_key:
            try:
                self.ai_analyzer = OpenAIAnalyzer()
                logger.info("AI analyzer initialized")
            except Exception as e:
                logger.warning(f"Could not initialize AI analyzer: {e}")

        # Google Sheets exporter (optional)
        self.sheets_exporter = None
        if self.config.google_sheets_credentials_file and self.config.google_sheet_id:
            try:
                self.sheets_exporter = GoogleSheetsExporter()
                logger.info("Google Sheets exporter initialized")
            except Exception as e:
                logger.warning(f"Could not initialize Google Sheets: {e}")

        logger.info("F0tron workflow initialized successfully")

    def run(
        self,
        limit: int = 20,
        export_to_sheets: bool = True,
        export_to_json: bool = True,
    ) -> BatchAnalysisResult:
        """
        Run the complete F0tron analysis workflow.

        Args:
            limit: Number of top gainers to analyze
            export_to_sheets: Whether to export to Google Sheets
            export_to_json: Whether to export to JSON

        Returns:
            BatchAnalysisResult with all analyzed stocks
        """
        start_time = time.time()
        logger.info(f"Starting F0tron analysis for top {limit} gainers...")

        try:
            # Step 1: Fetch pre-market gainers
            logger.info("Step 1: Fetching pre-market gainers...")
            gainers = self.data_aggregator.get_pre_market_gainers(
                limit=limit,
                min_price=self.config.min_stock_price,
                min_volume=self.config.min_volume,
            )
            logger.info(f"Found {len(gainers)} pre-market gainers")

            if not gainers:
                logger.warning("No gainers found!")
                return BatchAnalysisResult(
                    results=[],
                    total_analyzed=0,
                    successful=0,
                    failed=0,
                )

            # Step 2: Analyze each stock
            logger.info("Step 2: Analyzing stocks...")
            results = []
            failed_count = 0

            for i, stock in enumerate(gainers, 1):
                try:
                    logger.info(f"Analyzing {stock.ticker} ({i}/{len(gainers)})...")

                    result = self._analyze_stock(stock)
                    results.append(result)

                    logger.info(
                        f"{stock.ticker}: Score={result.ranking.total_score:.1f}, "
                        f"Risk={result.risk_level.value}, Rec={result.recommendation.value}"
                    )

                except Exception as e:
                    logger.error(f"Failed to analyze {stock.ticker}: {e}")
                    failed_count += 1
                    continue

            # Step 3: Rank stocks
            logger.info("Step 3: Ranking stocks...")
            ranked_results = self.stock_scorer.rank_stocks(results)

            # Step 4: Export results
            if export_to_sheets and self.sheets_exporter:
                try:
                    logger.info("Step 4: Exporting to Google Sheets...")
                    self.sheets_exporter.export_results(ranked_results)
                    logger.info("Successfully exported to Google Sheets")
                except Exception as e:
                    logger.error(f"Failed to export to Google Sheets: {e}")

            if export_to_json:
                try:
                    logger.info("Exporting to JSON...")
                    self._export_to_json(ranked_results)
                except Exception as e:
                    logger.error(f"Failed to export to JSON: {e}")

            # Calculate execution time
            execution_time = time.time() - start_time

            logger.info(f"Analysis complete in {execution_time:.1f}s")
            logger.info(f"Analyzed: {len(results)}, Failed: {failed_count}")

            return BatchAnalysisResult(
                results=ranked_results,
                total_analyzed=len(gainers),
                successful=len(results),
                failed=failed_count,
                execution_time_seconds=execution_time,
            )

        except Exception as e:
            logger.error(f"Workflow failed: {e}")
            raise F0tronError(f"Workflow execution failed: {str(e)}")

    def _analyze_stock(self, stock: Stock) -> AnalysisResult:
        """Analyze a single stock."""
        # Enrich stock data
        stock = self.data_aggregator.enrich_stock_data(stock)

        # Get historical data
        historical = self.data_aggregator.get_historical_data(stock.ticker, days=30)

        # Calculate technical indicators
        technical = self.technical_analyzer.calculate_indicators(stock, historical)

        # Get news
        news_items = self.data_aggregator.get_news(stock.ticker, limit=10)

        # Calculate sentiment (simplified for now)
        sentiment = SentimentAnalysis(
            ticker=stock.ticker,
            news_count=len(news_items),
            news_items=news_items,
            combined_sentiment=0.0,  # Placeholder
        )

        # AI analysis (if available)
        ai_analysis = None
        if self.ai_analyzer:
            try:
                ai_analysis = self.ai_analyzer.analyze_stock(
                    stock, news_items, technical.technical_score
                )
            except Exception as e:
                logger.warning(f"AI analysis failed for {stock.ticker}: {e}")

        # Calculate ranking score
        ranking = self.stock_scorer.score_stock(
            stock, technical, sentiment, ai_analysis
        )

        # Assess risk
        risk_level = self.stock_scorer.assess_risk_level(stock, technical, ranking)

        # Generate recommendation
        ai_rec = ai_analysis.recommendation if ai_analysis else None
        recommendation = self.stock_scorer.generate_recommendation(
            ranking, risk_level, ai_rec
        )

        # Build result
        result = AnalysisResult(
            stock=stock,
            technical=technical,
            sentiment=sentiment,
            ai_analysis=ai_analysis,
            ranking=ranking,
            risk_level=risk_level,
            recommendation=recommendation,
            confidence=ai_analysis.confidence if ai_analysis else 0.7,
        )

        return result

    def _export_to_json(self, results: List[AnalysisResult]):
        """Export results to JSON file."""
        import json
        from pathlib import Path

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"analysis_{timestamp}.json"

        data = {
            "timestamp": datetime.now().isoformat(),
            "total_stocks": len(results),
            "results": [
                {
                    "rank": r.ranking.rank if r.ranking else None,
                    "ticker": r.stock.ticker,
                    "company": r.stock.company_name,
                    "price": r.stock.current_price,
                    "premarket_change_pct": r.stock.premarket_change_pct,
                    "volume": r.stock.volume,
                    "relative_volume": r.stock.relative_volume,
                    "technical_score": r.technical.technical_score if r.technical else None,
                    "total_score": r.ranking.total_score if r.ranking else None,
                    "risk_level": r.risk_level.value,
                    "recommendation": r.recommendation.value,
                    "ai_summary": r.ai_analysis.summary if r.ai_analysis else None,
                }
                for r in results
            ],
        }

        with open(filename, "w") as f:
            json.dump(data, f, indent=2)

        logger.info(f"Exported results to {filename}")
