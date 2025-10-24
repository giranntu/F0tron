# F0tron

**AI-Powered Quantitative Trading Workflow System**

F0tron is an institutional-grade system that automates pre-market stock analysis, reducing preparation time from 1-2 hours to ~10 minutes. It combines market data, technical indicators, AI insights, and intelligent ranking to identify high-probability trading opportunities.

## Features

### 🚀 Core Capabilities

- **Multi-Source Data Aggregation**: Fetches data from Polygon.io, Finnhub, Alpha Vantage, and Yahoo Finance
- **Pre-Market Scanner**: Identifies top gainers with customizable filters
- **Technical Analysis**: 20+ indicators including RSI, MACD, Bollinger Bands, moving averages
- **AI-Powered Insights**: Uses OpenAI GPT-4 for news analysis, catalyst identification, and recommendations
- **Intelligent Ranking**: Multi-factor scoring algorithm with configurable weights
- **Automated Export**: Google Sheets integration and JSON/CSV output

### 📊 Analysis Components

1. **Market Data**
   - Real-time quotes and pre-market data
   - Volume analysis (relative volume, dollar volume)
   - Float size and liquidity metrics
   - 52-week high/low tracking

2. **Technical Indicators**
   - RSI (5, 9, 14 periods)
   - MACD (12, 26, 9)
   - Bollinger Bands
   - Moving Averages (SMA/EMA: 9, 20, 50, 200)
   - Average True Range (ATR)
   - VWAP

3. **News & Sentiment**
   - Multi-source news aggregation
   - Sentiment analysis
   - Catalyst identification (earnings, FDA, M&A, etc.)
   - News freshness scoring

4. **AI Analysis**
   - Automated news summarization
   - Catalyst classification
   - Risk assessment
   - Trading recommendations

5. **Ranking System**
   - Multi-factor scoring (0-100 scale)
   - Configurable weights
   - Risk-adjusted returns
   - Final recommendations

## Installation

### Prerequisites

- Python 3.9+
- API keys for data providers (see Configuration)

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/F0tron.git
cd F0tron

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# For development
pip install -r requirements-dev.txt

# Copy environment template
cp .env.example .env

# Edit .env with your API keys
nano .env  # or use your preferred editor
```

## Configuration

### Required API Keys

1. **Market Data** (choose one or more):
   - [Polygon.io](https://polygon.io) - Recommended, best for pre-market data
   - [Finnhub](https://finnhub.io) - Good alternative
   - [Alpha Vantage](https://www.alphavantage.co) - Free tier available
   - Yahoo Finance - No key needed (fallback)

2. **AI Analysis**:
   - [OpenAI](https://platform.openai.com) - For GPT-4 analysis

3. **News** (optional):
   - [NewsAPI](https://newsapi.org) - For news aggregation

4. **Google Sheets** (optional):
   - Google Service Account credentials (for automated export)

### Environment Variables

Edit `.env` file with your API keys:

```bash
# Market Data
POLYGON_API_KEY=your_key_here
FINNHUB_API_KEY=your_key_here
ALPHA_VANTAGE_API_KEY=your_key_here

# AI
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# News
NEWS_API_KEY=your_key_here

# Google Sheets
GOOGLE_SHEETS_CREDENTIALS_FILE=config/google_credentials.json
GOOGLE_SHEET_ID=your_sheet_id_here

# Application Settings
TOP_N_GAINERS=20
MIN_STOCK_PRICE=1.0
MIN_VOLUME=100000
LOG_LEVEL=INFO
```

### Configuration File

Edit `config/config.yaml` to customize:

- Data provider preferences
- Filter criteria (price, volume, market cap)
- Technical indicator parameters
- Ranking weights
- Output formats

## Usage

### Basic Usage

```bash
# Run analysis for top 20 pre-market gainers
python scripts/run_analysis.py

# Analyze top 50 gainers
python scripts/run_analysis.py --limit 50

# Skip Google Sheets export
python scripts/run_analysis.py --no-sheets

# Enable debug logging
python scripts/run_analysis.py --debug
```

### Google Sheets Integration

1. Create a Google Cloud project
2. Enable Google Sheets API
3. Create a service account and download credentials JSON
4. Share your target Google Sheet with the service account email
5. Update `.env` with credentials path and sheet ID

### Output Formats

F0tron generates multiple output formats:

1. **Google Sheets**: Live updating spreadsheet with formatted data
2. **JSON**: Detailed analysis results (`output/analysis_YYYYMMDD_HHMMSS.json`)
3. **CSV**: Tabular export (configurable)
4. **Console**: Real-time progress and summary

## Architecture

F0tron follows clean architecture principles with clear separation of concerns:

```
├── src/
│   ├── core/           # Business logic and models
│   ├── data/           # Data providers and aggregation
│   ├── analysis/       # Technical, sentiment, and AI analysis
│   ├── ranking/        # Scoring and ranking algorithms
│   ├── output/         # Export and reporting
│   └── utils/          # Utilities (config, logging, retry)
├── config/             # Configuration files
├── scripts/            # Executable scripts
├── tests/              # Test suite
└── docs/               # Documentation
```

### Key Design Principles

1. **Modularity**: Each component is independent and testable
2. **Extensibility**: Easy to add new data providers or indicators
3. **Reliability**: Robust error handling and retry logic
4. **Performance**: Parallel API calls and intelligent caching
5. **Maintainability**: Clean code, type hints, comprehensive documentation

## Ranking Algorithm

F0tron uses a sophisticated multi-factor scoring system:

```
Total Score = Σ (Factor_Score × Weight)

Factors:
- Pre-market change (20%)
- Relative volume (15%)
- Technical indicators (15%)
- News sentiment (15%)
- Catalyst quality (15%)
- Social sentiment (5%)
- Liquidity (10%)
- Risk-adjusted metrics (5%)
```

### Customizing Weights

Edit `config/config.yaml`:

```yaml
ranking:
  weights:
    premarket_change: 0.20
    relative_volume: 0.15
    technical_score: 0.15
    # ... customize as needed
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_technical.py
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/
pylint src/
```

## Roadmap

### Phase 1 (Current)
- ✅ Multi-provider data aggregation
- ✅ Technical analysis engine
- ✅ AI-powered insights
- ✅ Ranking algorithm
- ✅ Google Sheets export

### Phase 2 (Future)
- [ ] Machine learning-based ranking
- [ ] Real-time WebSocket data feeds
- [ ] Options flow analysis
- [ ] Backtesting engine
- [ ] Web dashboard (React)
- [ ] Mobile notifications
- [ ] Portfolio tracking

### Phase 3 (Advanced)
- [ ] Multi-timeframe analysis
- [ ] Custom indicator builder
- [ ] Strategy optimization
- [ ] Paper trading integration
- [ ] Risk management tools

## Performance

F0tron is optimized for speed:

- Parallel API calls using `asyncio`
- Intelligent caching (Redis/SQLite)
- Connection pooling
- Batch processing

**Typical Performance**:
- Analyzing 20 stocks: ~30-60 seconds
- Analyzing 50 stocks: ~2-3 minutes

(Performance depends on API limits and network speed)

## Disclaimer

⚠️ **Important**: F0tron is for informational purposes only. It is NOT financial advice. Always do your own research and consult with a licensed financial advisor before making investment decisions. Trading stocks involves substantial risk of loss.

## License

MIT License

---

**Made with precision engineering principles**

*"From 2 hours to 10 minutes. That's the power of automation."*
