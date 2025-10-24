"""
Google Sheets integration for outputting analysis results.
"""

from typing import List, Optional
import logging
from datetime import datetime

try:
    import gspread
    from google.oauth2.service_account import Credentials
    GSPREAD_AVAILABLE = True
except ImportError:
    GSPREAD_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("gspread not installed. Google Sheets export will not be available.")

from ..core.models import AnalysisResult
from ..core.exceptions import OutputError
from ..utils.config import get_config

logger = logging.getLogger(__name__)


class GoogleSheetsExporter:
    """Export analysis results to Google Sheets."""

    def __init__(self, credentials_file: Optional[str] = None, sheet_id: Optional[str] = None):
        if not GSPREAD_AVAILABLE:
            raise OutputError("gspread library not installed")

        config = get_config()
        self.credentials_file = credentials_file or config.google_sheets_credentials_file
        self.sheet_id = sheet_id or config.google_sheet_id

        if not self.credentials_file or not self.sheet_id:
            raise OutputError("Google Sheets credentials or sheet ID not configured")

        # Initialize client
        try:
            scopes = [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive",
            ]
            creds = Credentials.from_service_account_file(
                self.credentials_file, scopes=scopes
            )
            self.client = gspread.authorize(creds)
            self.spreadsheet = self.client.open_by_key(self.sheet_id)

            logger.info(f"Google Sheets exporter initialized for sheet {self.sheet_id}")

        except Exception as e:
            raise OutputError(f"Failed to initialize Google Sheets: {e}")

    def export_results(
        self,
        results: List[AnalysisResult],
        worksheet_name: str = "Pre-Market Analysis",
    ) -> None:
        """
        Export analysis results to Google Sheets.

        Args:
            results: List of AnalysisResult objects
            worksheet_name: Name of the worksheet
        """
        try:
            # Get or create worksheet
            try:
                worksheet = self.spreadsheet.worksheet(worksheet_name)
                worksheet.clear()  # Clear existing data
            except gspread.WorksheetNotFound:
                worksheet = self.spreadsheet.add_worksheet(
                    title=worksheet_name, rows=100, cols=20
                )

            # Prepare data
            headers = [
                "Rank",
                "Ticker",
                "Company",
                "Price",
                "PM Change %",
                "PM Change $",
                "Volume",
                "Rel. Volume",
                "Technical",
                "Sentiment",
                "Catalyst",
                "AI Summary",
                "Risk",
                "Recommendation",
                "Score",
                "Updated",
            ]

            rows = [headers]

            for result in results:
                stock = result.stock
                technical = result.technical
                sentiment = result.sentiment
                ai = result.ai_analysis
                ranking = result.ranking

                row = [
                    ranking.rank if ranking else "",
                    stock.ticker,
                    stock.company_name or "",
                    f"${stock.current_price:.2f}",
                    f"{stock.premarket_change_pct:+.2f}%" if stock.premarket_change_pct else "",
                    f"${stock.premarket_change:+.2f}" if stock.premarket_change else "",
                    f"{stock.volume:,}",
                    f"{stock.relative_volume:.2f}x" if stock.relative_volume else "",
                    f"{technical.technical_score:.0f}/100" if technical and technical.technical_score else "",
                    f"{sentiment.combined_sentiment:+.2f}" if sentiment and sentiment.combined_sentiment else "",
                    ai.catalyst.catalyst_type.value if ai and ai.catalyst else "",
                    ai.summary[:100] + "..." if ai and ai.summary else "",
                    result.risk_level.value,
                    result.recommendation.value,
                    f"{ranking.total_score:.1f}" if ranking else "",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ]
                rows.append(row)

            # Write to sheet
            worksheet.update(range_name="A1", values=rows)

            # Format header row
            worksheet.format("A1:P1", {
                "textFormat": {"bold": True},
                "backgroundColor": {"red": 0.2, "green": 0.2, "blue": 0.2},
                "textFormat": {"foregroundColor": {"red": 1, "green": 1, "blue": 1}},
            })

            # Apply conditional formatting for recommendations
            self._apply_formatting(worksheet, len(results))

            logger.info(f"Exported {len(results)} results to Google Sheets")

        except Exception as e:
            logger.error(f"Failed to export to Google Sheets: {e}")
            raise OutputError(f"Export failed: {str(e)}")

    def _apply_formatting(self, worksheet, num_rows: int):
        """Apply conditional formatting to the worksheet."""
        # Color code recommendations (column N)
        # Green for BUY/STRONG_BUY, Yellow for WATCH, Red for AVOID
        pass  # Implement if needed

    def test_connection(self) -> bool:
        """Test Google Sheets connection."""
        try:
            _ = self.spreadsheet.title
            logger.info("Google Sheets connection test: SUCCESS")
            return True
        except Exception as e:
            logger.error(f"Google Sheets connection test: FAILED - {e}")
            return False
