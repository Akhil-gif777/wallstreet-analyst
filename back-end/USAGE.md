# Market Analyst - Usage Guide

## Quick Start

### 1. Prerequisites

Make sure you have the following installed:

- **Python 3.11+**
- **MongoDB** (running on localhost:27017)
- **Ollama** (with llama3.1:8b model)
- **uv package manager**

### 2. Installation

```bash
# Run setup script
chmod +x scripts/setup_env.sh
./scripts/setup_env.sh

# Or manually:
uv sync
cp .env.example .env
# Edit .env with your API keys
```

### 3. Configure API Keys

Edit `.env` file with your API keys:

```env
NEWS_API_KEY=574cbe4b2cbe4170bfd195df99d4f0f1
FMP_API_KEY=DxIMFIx5e9KT8iGayXCHMdYasiLtdrIQ
REDDIT_CLIENT_ID=GnPIf2IWiPPIwKwaiR7sPw
REDDIT_CLIENT_SECRET=GaMaUT5eZz_ZbBCrJA9dRX0x140pKA
```

### 4. Start Services

**Terminal 1 - MongoDB:**
```bash
mongod --config /usr/local/etc/mongod.conf
# Or just: mongod
```

**Terminal 2 - Ollama:**
```bash
ollama serve
```

**Terminal 3 - Market Analyst:**
```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Run Analysis

**Option A: Via API**

```bash
# Trigger analysis
curl -X POST http://localhost:8000/api/v1/analyze/run

# Check status
curl http://localhost:8000/api/v1/analyze/status

# Get latest report
curl http://localhost:8000/api/v1/reports/latest
```

**Option B: Via Script**

```bash
uv run python scripts/run_analysis.py
```

**Option C: Interactive API Docs**

Visit: http://localhost:8000/docs

## API Endpoints

### Analysis

- `POST /api/v1/analyze/run` - Trigger full analysis pipeline
- `GET /api/v1/analyze/status` - Get analysis status

### Reports

- `GET /api/v1/reports/latest` - Get most recent report
- `GET /api/v1/reports/{date}` - Get report by date (YYYY-MM-DD)

### Insights

- `GET /api/v1/insights/stock/{ticker}` - Get insights for specific stock
- `GET /api/v1/insights/sector/{sector}` - Get insights for specific sector

### System

- `GET /api/v1/health` - System health check
- `GET /` - Root endpoint with API info

## Understanding the Output

### Market Report Structure

```json
{
  "report_id": "report_2024-01-15_14-30-00",
  "report_date": "2024-01-15T14:30:00Z",
  "market_narrative": {
    "market_regime": "risk_on",
    "dominant_themes": ["AI infrastructure", "Rate cuts"],
    "sector_rankings": [...],
    "narrative_summary": "..."
  },
  "sector_summary": [...],
  "top_stock_insights": [...],
  "markdown_report": "...",
  "metadata": {
    "articles_fetched": 287,
    "tickers_analyzed": 145
  }
}
```

### Confidence Tiers

- **High Confidence (≥0.85)**: Strong signals, multiple sources, recent data
- **Emerging Themes (0.70-0.85)**: Moderate confidence, worth monitoring
- **Watchlist (0.60-0.70)**: Lower confidence, early signals

### Market Regimes

- **risk_on**: Broad market optimism (>70% sectors positive)
- **risk_off**: Broad market pessimism (>70% sectors negative)
- **rotation**: Sector rotation in progress
- **mixed**: Mixed signals across sectors
- **uncertain**: Low conviction

## Agent Pipeline Flow

```
1. News Fetcher → Fetches 100-300 articles from NewsAPI, FMP, Reddit
2. Entity Extractor → Extracts tickers, sectors, themes using Ollama
3. Sector Classifier → Validates sectors against GICS taxonomy
4. Sector Mapper → Maps sectors to related stocks
5. Stock Data → Fetches price/volume/fundamentals (yfinance/FMP)
6. Stock Analyst → Performs micro-level analysis per stock
7. Sector Analyst → Aggregates stocks → sector-level insights
8. Market Fusion → Synthesizes all sectors → market narrative
9. Sentiment Scorer → Quantifies sentiment & confidence scores
10. Insight Aggregator → Deduplicates, ranks, filters insights
11. Report Generator → Outputs JSON, Markdown, Table formats
```

## Troubleshooting

### MongoDB Connection Issues

```bash
# Check if MongoDB is running
ps aux | grep mongod

# Start MongoDB
mongod --dbpath /usr/local/var/mongodb
```

### Ollama Issues

```bash
# Check if Ollama is running
ollama list

# Pull model if missing
ollama pull llama3.1:8b

# Test Ollama
ollama run llama3.1:8b "Hello"
```

### No Articles Fetched

- Check API keys in `.env`
- Verify NewsAPI rate limits (100 calls/day)
- Check internet connection

### Low Confidence Insights

- Normal for limited data
- Run multiple times to accumulate more signals
- Check that articles are relevant to stocks/markets

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=html

# Run specific test
uv run pytest tests/test_basic.py -v
```

## Development

```bash
# Format code
uv run black app/

# Lint code
uv run ruff check app/

# Type checking (if using mypy)
uv run mypy app/
```

## Performance Tips

1. **Use caching**: Set `ENABLE_CACHING=true` in `.env`
2. **Limit articles**: Adjust `MAX_ARTICLES_PER_RUN` (default 300)
3. **Run during market hours**: Better data availability
4. **Monitor Ollama**: Can be CPU intensive, consider GPU acceleration

## Next Steps

1. **Schedule Regular Analysis**: Use cron or systemd timers
2. **Build Frontend**: Create dashboard for visualizing insights
3. **Add Alerts**: Email/Slack notifications for high-confidence insights
4. **Expand Data Sources**: Add more news APIs, Twitter, etc.
5. **Fine-tune LLM**: Train custom model for better entity extraction

## Support

For issues or questions:
- Check logs: Look for errors in console output
- Enable debug logging: Set `LOG_LEVEL=DEBUG` in `.env`
- Review MongoDB data: Use MongoDB Compass to inspect collections

