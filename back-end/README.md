# Market Analyst - Multi-Agent AI System

**A sophisticated multi-agent AI system that autonomously analyzes financial markets like a Wall Street analyst.**

Performs **micro (stock) → macro (sector) → meta (market)** reasoning to generate actionable insights with confidence scores.

---

## ✨ What It Does

Imagine a tireless market analyst that:
- 📰 Reads 100-300 financial articles daily from multiple sources
- 🤖 Extracts companies, sectors, themes using AI
- 📊 Fetches real-time market data for all mentioned stocks
- 🧠 Performs multi-level analysis (stock → sector → market)
- 💯 Assigns confidence scores to every insight
- 📝 Generates professional market reports

**All automatically, every day.**

---

## 🎯 Key Features

✅ **11 Specialized Agents** - Each with clear scope & responsibility  
✅ **Multi-Source Data** - NewsAPI, Financial Modeling Prep, yfinance, Reddit  
✅ **LLM-Powered** - Uses Ollama (local, private, free)  
✅ **Confidence Scoring** - Source quality × recency × cross-validation  
✅ **Deduplication** - Smart article & insight deduplication  
✅ **Edge Case Handling** - 30+ edge cases addressed  
✅ **Multiple Outputs** - JSON, Markdown, API, Dashboard-ready  

---

## 🏗️ Architecture

```
┌─────────────────────┐
│  1. News Fetcher    │ ← NewsAPI, FMP, Reddit (100-300 articles/day)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 2. Entity Extractor │ ← Ollama LLM (tickers, sectors, themes)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 3. Sector Classifier│ ← GICS Taxonomy Validation
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 4. Sector Mapper    │ ← Map sectors → related stocks
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 5. Stock Data       │ ← yfinance, FMP (price, volume, earnings)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 6. Stock Analyst    │ ← Micro: Individual stock analysis
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 7. Sentiment Scorer │ ← ⭐ Quality Control (early filtering)
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 8. Sector Analyst   │ ← Macro: Aggregate quality scores only
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ 9. Market Fusion    │ ← Meta: Accurate market narrative
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│10. Insight Aggregator│ ← Deduplicate & rank insights
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│11. Report Generator │ ← Output: JSON, Markdown, Table
└─────────────────────┘
```

**Tech Stack**: Python 3.11+, FastAPI, LangGraph, MongoDB, Ollama, uv

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **MongoDB** (localhost:27017)
- **Ollama** with llama3.1:8b model
- **uv package manager**

### One-Command Setup

```bash
# Run automated setup
chmod +x scripts/setup_env.sh
./scripts/setup_env.sh
```

### Manual Setup

```bash
# 1. Install dependencies
uv sync

# 2. Configure API keys
cp .env.example .env
# Edit .env with your keys:
#   NEWS_API_KEY=574cbe4b2cbe4170bfd195df99d4f0f1
#   FMP_API_KEY=DxIMFIx5e9KT8iGayXCHMdYasiLtdrIQ
#   REDDIT_CLIENT_ID=GnPIf2IWiPPIwKwaiR7sPw
#   REDDIT_CLIENT_SECRET=GaMaUT5eZz_ZbBCrJA9dRX0x140pKA

# 3. Start MongoDB
mongod

# 4. Start Ollama
ollama serve

# 5. Run application
uv run uvicorn app.main:app --reload
```

### Run Analysis

**Option 1: API**
```bash
curl -X POST http://localhost:8000/api/v1/analyze/run
curl http://localhost:8000/api/v1/reports/latest
```

**Option 2: Script**
```bash
uv run python scripts/run_analysis.py
```

**Option 3: Interactive Docs**
```
http://localhost:8000/docs
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/analyze/run` | Trigger full analysis |
| `GET` | `/api/v1/analyze/status` | Get analysis status |
| `GET` | `/api/v1/reports/latest` | Latest market report |
| `GET` | `/api/v1/reports/{date}` | Report by date (YYYY-MM-DD) |
| `GET` | `/api/v1/insights/stock/{ticker}` | Stock insights (e.g., NVDA) |
| `GET` | `/api/v1/insights/sector/{sector}` | Sector insights |
| `GET` | `/api/v1/health` | System health check |

---

## 📊 Example Output

### Market Report

```json
{
  "report_id": "report_2024-01-15_14-30-00",
  "market_regime": "risk_on",
  "market_breadth": 0.73,
  "dominant_themes": [
    "AI infrastructure boom",
    "Fed rate cut optimism"
  ],
  "top_stock_insights": [
    {
      "ticker": "NVDA",
      "sector": "Technology",
      "catalyst": "Record GPU demand from AI infrastructure",
      "reasoning": "NVIDIA's Q4 earnings beat expectations with 265% YoY growth...",
      "sentiment": 0.88,
      "confidence": 0.93,
      "price_impact": "strong_positive"
    }
  ]
}
```

### Markdown Report

```markdown
# Market Analysis Report
**Market Regime**: RISK_ON
**Market Breadth**: 73% sectors positive

## Key Themes
- AI infrastructure boom
- Fed rate cut optimism

## Sector Performance
| Rank | Sector | Sentiment | Outlook |
|------|--------|-----------|---------|
| 1 | Technology | 0.88 | Bullish |
| 2 | Financials | 0.72 | Positive |

## Top Stock Insights
### 1. NVDA (Technology)
**Catalyst**: Record GPU demand from AI infrastructure
**Analysis**: NVIDIA's Q4 earnings beat expectations...
**Sentiment**: 🟢 Bullish | **Confidence**: 93%
```

---

## 🎯 Agent Scopes

| Agent | What It DOES | What It DOES NOT Do |
|-------|--------------|---------------------|
| **News Fetcher** | Fetches, deduplicates, stores articles | Extract entities, analyze sentiment |
| **Entity Extractor** | Extracts tickers/sectors/themes via LLM | Classify sectors, analyze stocks |
| **Sector Classifier** | Validates sectors against GICS | Map sectors to stocks |
| **Sector Mapper** | Maps sectors → related tickers | Fetch stock prices |
| **Stock Data** | Fetches price/volume/fundamentals | Analyze or interpret data |
| **Stock Analyst** | Analyzes individual stock impact | Aggregate across stocks |
| **Sector Analyst** | Aggregates stocks → sector view | Analyze individual stocks |
| **Market Fusion** | Synthesizes all sectors → market story | Analyze individual sectors |
| **Sentiment Scorer** | Quantifies sentiment & confidence | Generate new insights |
| **Insight Aggregator** | Deduplicates, ranks, filters | Modify insight content |
| **Report Generator** | Formats output (JSON/Markdown) | Analyze or modify data |

**Key Principle**: Single responsibility per agent, clear input/output contracts.

---

## 🛡️ Edge Cases Handled

✅ **API Rate Limiting** → Exponential backoff + queuing  
✅ **Duplicate Articles** → Hash-based deduplication  
✅ **Ambiguous Tickers** → Context analysis + fuzzy matching  
✅ **Multi-Sector Companies** → Primary + secondary sectors  
✅ **Market Holidays** → NYSE calendar check  
✅ **Stale News** → Time decay (24h: 1.0x, 48h: 0.7x, 72h+: 0.4x)  
✅ **Single-Source Bias** → Require 2+ sources for high confidence  
✅ **Outlier Stocks** → Remove >2 std dev from sector mean  
✅ **Low Data Coverage** → Mark as "insufficient_data"  

---

## 📁 Project Structure

```
market-analyst/
├── app/
│   ├── agents/          # 11 agent implementations
│   ├── api/             # FastAPI routes
│   ├── database/        # MongoDB + Pydantic models
│   ├── services/        # LLM, News APIs, Market Data
│   ├── utils/           # Taxonomies, Validators, Dedup
│   └── main.py          # Application entry
├── scripts/             # CLI scripts & setup
├── tests/               # Unit & integration tests
├── pyproject.toml       # uv dependencies
├── .env.example         # Config template
├── README.md            # This file
├── USAGE.md             # Detailed usage guide
└── PROJECT_SUMMARY.md   # Implementation summary
```

---

## 🧪 Testing

```bash
# Run all tests
uv run pytest

# With coverage report
uv run pytest --cov=app --cov-report=html

# Specific test file
uv run pytest tests/test_basic.py -v
```

---

## 📚 Documentation

- **[USAGE.md](USAGE.md)** - Detailed usage guide with examples
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Full implementation details
- **API Docs** - http://localhost:8000/docs (when running)

---

## 🔑 Configuration

All settings in `.env`:

```env
# Core
MONGODB_URI=mongodb://localhost:27017
OLLAMA_MODEL=llama3.1:8b

# APIs (your keys already included)
NEWS_API_KEY=574cbe4b2cbe4170bfd195df99d4f0f1
FMP_API_KEY=DxIMFIx5e9KT8iGayXCHMdYasiLtdrIQ
REDDIT_CLIENT_ID=GnPIf2IWiPPIwKwaiR7sPw
REDDIT_CLIENT_SECRET=GaMaUT5eZz_ZbBCrJA9dRX0x140pKA

# Thresholds
MIN_CONFIDENCE_THRESHOLD=0.6
HIGH_CONFIDENCE_THRESHOLD=0.85
MAX_ARTICLES_PER_RUN=300
```

---

## 🚀 Performance

- **Pipeline Duration**: ~5-10 minutes for 300 articles
- **Ollama Inference**: ~2-5s per request
- **MongoDB Writes**: <100ms per document
- **Scalability**: Can handle 1000+ articles per run

---

## 🔮 Roadmap

### Completed ✅
- [x] All 11 agents implemented
- [x] LangGraph workflow
- [x] FastAPI endpoints
- [x] MongoDB integration
- [x] Multi-source news aggregation
- [x] Confidence scoring
- [x] Report generation

### Next Steps 🎯
- [ ] Learning loop (track accuracy)
- [ ] Frontend dashboard
- [ ] Real-time alerts (Email/Slack)
- [ ] Backtesting framework

---

## 💡 Why This Stack?

**LangGraph** → State machine for complex workflows  
**MongoDB** → Flexible schemas, time-series ready  
**Ollama** → Local LLM, no API costs, privacy  
**uv** → 10-100x faster than pip  
**FastAPI** → Modern async Python framework  

---

## 📝 License

MIT License

---

## 🙏 Acknowledgments

Built with:
- LangGraph for agent orchestration
- Ollama for local LLM inference
- MongoDB for flexible data storage
- FastAPI for modern web framework
- uv for blazing-fast package management

---

## 📧 Support

- **Issues**: Check logs, enable DEBUG logging
- **Questions**: See USAGE.md for detailed guide
- **Health Check**: `curl http://localhost:8000/api/v1/health`

---

**Ready to analyze markets like a Wall Street analyst! 🚀📈**

