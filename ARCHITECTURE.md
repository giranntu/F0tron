# F0tron Architecture Design

## Overview
F0tron is an institutional-grade AI-powered quantitative trading workflow system designed to automate pre-market analysis and reduce preparation time from 1-2 hours to ~10 minutes.

## Design Principles

### 1. Clean Architecture
- **Separation of Concerns**: Each layer has a single responsibility
- **Dependency Inversion**: High-level modules don't depend on low-level modules
- **Testability**: Every component is unit-testable
- **Maintainability**: Code follows strict style guidelines (PEP 8, type hints)

### 2. Linus Torvalds Standards
- **Code Quality**: Clean, readable, well-documented
- **Performance**: Optimized for speed and resource usage
- **Reliability**: Robust error handling and graceful degradation
- **Scalability**: Designed to handle future feature additions

### 3. Meta ML Research Standards
- **Feature Engineering**: Rich, well-researched features
- **Reproducibility**: Deterministic results, versioned data
- **Experimentation**: Easy A/B testing of ranking algorithms
- **Monitoring**: Comprehensive logging and metrics

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                    │
│          (CLI, Web Dashboard, Google Sheets)                │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                   Orchestration Layer                       │
│        (Workflow Engine, Task Scheduler, Cache)             │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────────────┐  ┌────────────────┐  ┌───────────────┐
│  Data Layer   │  │ Analysis Layer │  │ Ranking Layer │
├───────────────┤  ├────────────────┤  ├───────────────┤
│ • Market Data │  │ • Technical    │  │ • ML Models   │
│ • News API    │  │ • Sentiment    │  │ • Scoring     │
│ • Social      │  │ • AI Engine    │  │ • Filtering   │
│ • Options     │  │ • Risk Metrics │  │ • Backtesting │
└───────────────┘  └────────────────┘  └───────────────┘
```

## Directory Structure

```
F0tron/
├── src/
│   ├── __init__.py
│   ├── core/                      # Core business logic
│   │   ├── __init__.py
│   │   ├── workflow.py            # Main workflow orchestrator
│   │   ├── models.py              # Data models (Pydantic)
│   │   └── exceptions.py          # Custom exceptions
│   │
│   ├── data/                      # Data acquisition layer
│   │   ├── __init__.py
│   │   ├── providers/             # API clients
│   │   │   ├── __init__.py
│   │   │   ├── base.py           # Abstract base provider
│   │   │   ├── alpha_vantage.py  # Alpha Vantage client
│   │   │   ├── finnhub.py        # Finnhub client
│   │   │   ├── polygon.py        # Polygon.io client
│   │   │   ├── news_api.py       # NewsAPI client
│   │   │   └── yahoo_finance.py  # Yahoo Finance client
│   │   ├── aggregator.py          # Data aggregation logic
│   │   └── cache.py              # Caching mechanism (Redis/SQLite)
│   │
│   ├── analysis/                  # Analysis layer
│   │   ├── __init__.py
│   │   ├── technical/            # Technical analysis
│   │   │   ├── __init__.py
│   │   │   ├── indicators.py    # RSI, MACD, Bollinger, etc.
│   │   │   ├── patterns.py      # Chart patterns
│   │   │   └── volume.py        # Volume analysis
│   │   ├── sentiment/           # Sentiment analysis
│   │   │   ├── __init__.py
│   │   │   ├── news.py          # News sentiment
│   │   │   └── social.py        # Social media sentiment
│   │   ├── ai/                  # AI integration
│   │   │   ├── __init__.py
│   │   │   ├── openai_client.py # OpenAI GPT integration
│   │   │   ├── claude_client.py # Anthropic Claude integration
│   │   │   ├── prompts.py       # Prompt templates
│   │   │   └── catalyst.py      # Catalyst identification
│   │   └── features.py          # Feature engineering
│   │
│   ├── ranking/                  # Ranking and scoring
│   │   ├── __init__.py
│   │   ├── scorer.py            # Multi-factor scoring
│   │   ├── ml_ranker.py         # ML-based ranking
│   │   └── filters.py           # Stock filtering logic
│   │
│   ├── output/                   # Output layer
│   │   ├── __init__.py
│   │   ├── google_sheets.py     # Google Sheets integration
│   │   ├── report.py            # PDF/HTML report generation
│   │   └── formatters.py        # Data formatters
│   │
│   └── utils/                    # Utilities
│       ├── __init__.py
│       ├── logger.py            # Logging configuration
│       ├── config.py            # Configuration management
│       ├── retry.py             # Retry logic with backoff
│       └── validators.py        # Data validation
│
├── config/                       # Configuration files
│   ├── config.yaml              # Main configuration
│   ├── features.yaml            # Feature definitions
│   ├── ranking.yaml             # Ranking parameters
│   └── .env.template            # Environment variables template
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── fixtures/                # Test fixtures
│
├── scripts/                      # Executable scripts
│   ├── run_analysis.py          # Main entry point
│   ├── backtest.py              # Backtesting script
│   └── setup_gsheets.py         # Google Sheets setup
│
├── docs/                         # Documentation
│   ├── api_providers.md         # API provider documentation
│   ├── features.md              # Feature descriptions
│   ├── configuration.md         # Configuration guide
│   └── deployment.md            # Deployment guide
│
├── requirements.txt              # Production dependencies
├── requirements-dev.txt          # Development dependencies
├── setup.py                      # Package setup
├── .gitignore                   # Git ignore rules
├── .env.example                 # Example environment variables
└── README.md                    # Project README
```

## Key Features

### Market Data Features
1. **Pre-market Metrics**
   - % Change (pre-market)
   - Absolute price change
   - Current price vs VWAP
   - Gap % from previous close

2. **Volume Analysis**
   - Relative Volume (vs 30-day average)
   - Volume Rate of Change
   - Dollar volume
   - Float rotation %

3. **Stock Fundamentals**
   - Market cap
   - Float size
   - Short interest %
   - Shares outstanding

### Technical Indicators
- RSI (multiple periods: 5, 9, 14)
- MACD (12, 26, 9)
- Bollinger Bands (20, 2)
- Average True Range (ATR)
- Support/Resistance levels
- Moving averages (SMA, EMA: 9, 20, 50, 200)
- Stochastic Oscillator
- Volume Weighted Average Price (VWAP)

### News & Catalyst Analysis
- News headline sentiment score (-1 to +1)
- Catalyst type classification:
  - Earnings (beat/miss)
  - FDA approval
  - Merger/Acquisition
  - Analyst upgrade/downgrade
  - Product launch
  - Contract win
  - Insider buying/selling
- News freshness (minutes since publication)
- Source credibility score
- News volume (number of articles)

### Social Sentiment
- Twitter/StockTwits mentions (volume)
- Reddit WallStreetBets activity
- Sentiment polarity (bullish/bearish %)
- Social media momentum (trend)

### Options Data (Optional)
- Put/Call ratio
- Unusual options activity
- Implied volatility (IV)
- IV percentile

### Sector Analysis
- Sector momentum
- Correlation with sector ETF
- Relative strength vs sector
- Sector rank

## AI Integration

### OpenAI GPT Integration
**Purpose**: Summarize news, identify catalysts, provide trading insights

**Prompts**:
1. **News Summarization**
   - Input: Raw news articles
   - Output: Concise summary, key points, catalyst type

2. **Catalyst Analysis**
   - Input: News + stock data
   - Output: Catalyst classification, bullish/bearish signal, conviction level

3. **Ranking Recommendation**
   - Input: All processed data
   - Output: Trade-worthiness score, key reasons, risk factors

### Anthropic Claude Integration (Optional)
- Alternative/backup to OpenAI
- Potentially better for complex analysis
- More conservative risk assessment

## Ranking Algorithm

### Multi-Factor Scoring Model

```python
Total Score =
    (PreMarket_Change * W1) +
    (Relative_Volume * W2) +
    (Technical_Score * W3) +
    (News_Sentiment * W4) +
    (Catalyst_Quality * W5) +
    (Social_Sentiment * W6) +
    (Liquidity_Score * W7) +
    (Risk_Adjusted_Score * W8)
```

### Configurable Weights
- Weights stored in `config/ranking.yaml`
- Easy to adjust based on market conditions
- Support for different strategies (momentum, breakout, earnings play)

### ML-Based Ranking (Future)
- Train on historical data
- Features: All technical + fundamental + sentiment
- Target: Next-day performance
- Model: LightGBM or XGBoost

## Output Formats

### Google Sheets
**Columns**:
1. Rank
2. Ticker
3. Company Name
4. Pre-Market %
5. Price
6. Relative Volume
7. Technical Score
8. News Sentiment
9. Catalyst Type
10. AI Summary
11. Social Buzz
12. Risk Level
13. Action (Buy/Watch/Pass)

**Color Coding**:
- Green: High conviction
- Yellow: Medium conviction
- Red: High risk

### PDF Report
- Executive summary
- Top 10 ranked tickers
- Detailed analysis for each
- Risk warnings
- Market context

## Configuration Management

### Environment Variables (.env)
```
# API Keys
ALPHA_VANTAGE_API_KEY=your_key
FINNHUB_API_KEY=your_key
POLYGON_API_KEY=your_key
NEWS_API_KEY=your_key
OPENAI_API_KEY=your_key

# Google Sheets
GOOGLE_SHEETS_CREDENTIALS_FILE=path/to/credentials.json
GOOGLE_SHEET_ID=your_sheet_id

# Cache
CACHE_BACKEND=redis  # or sqlite
REDIS_URL=redis://localhost:6379

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/f0tron.log
```

### config.yaml
```yaml
data:
  providers:
    - alpha_vantage
    - finnhub
    - polygon
  cache_ttl: 300  # 5 minutes

analysis:
  technical:
    rsi_periods: [5, 9, 14]
    moving_averages: [9, 20, 50, 200]
  sentiment:
    news_lookback_hours: 24
    social_lookback_hours: 4

ranking:
  top_n: 20  # Top 20 gainers
  min_volume: 1000000  # Minimum volume
  min_price: 1.0  # Minimum price
  max_price: 500.0  # Maximum price

output:
  formats: [google_sheets, pdf]
  google_sheets:
    sheet_name: "Pre-Market Analysis"
    update_mode: overwrite  # or append
```

## Error Handling

### Retry Logic
- Exponential backoff for API calls
- Max retries: 3
- Timeout: 10 seconds per request

### Graceful Degradation
- If one data provider fails, continue with others
- Cache fallback when APIs are unavailable
- Partial results better than no results

### Logging
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Separate log files for different components
- Rotation: Daily, keep 30 days

## Performance Optimizations

1. **Parallel API Calls**: Use `asyncio` for concurrent requests
2. **Caching**: Redis for hot data, SQLite for historical
3. **Batch Processing**: Process multiple tickers simultaneously
4. **Connection Pooling**: Reuse HTTP connections
5. **Lazy Loading**: Load data only when needed

## Testing Strategy

### Unit Tests
- 90%+ code coverage
- Mock external APIs
- Test edge cases

### Integration Tests
- Test API integrations (with test keys)
- Test data flow through entire pipeline
- Test output generation

### Backtesting
- Historical performance of ranking algorithm
- Compare against buy-and-hold
- Sharpe ratio, win rate, max drawdown

## Security

1. **API Keys**: Never commit to git, use .env
2. **Input Validation**: Sanitize all user inputs
3. **Rate Limiting**: Respect API rate limits
4. **Credentials**: Use Google OAuth for Sheets API

## Future Enhancements

1. **Real-time Monitoring**: WebSocket connections for live data
2. **Alerting**: Email/SMS/Telegram notifications
3. **Web Dashboard**: React-based UI for visualization
4. **Backtesting Engine**: Comprehensive strategy testing
5. **Portfolio Management**: Track positions, P&L
6. **Risk Management**: Position sizing, stop-loss suggestions
7. **Multi-timeframe Analysis**: Intraday + swing trading
8. **Machine Learning**: Predictive models for price movement

## Dependencies

### Core
- Python 3.9+
- pandas, numpy
- requests, httpx (async)
- pydantic (data validation)

### Analysis
- ta-lib (technical indicators)
- scikit-learn (ML)
- transformers (NLP)

### AI
- openai
- anthropic

### Output
- gspread (Google Sheets)
- reportlab (PDF)
- matplotlib, seaborn (charts)

### Infrastructure
- redis (caching)
- celery (task queue, optional)
- fastapi (API server, optional)

## License
MIT
