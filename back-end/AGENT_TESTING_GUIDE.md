# 🧪 Agent Testing Guide

## 🎯 Individual Agent Tests

Test each agent in isolation to understand what it does and verify it's working correctly.

---

## 📋 **Available Tests**

| # | Agent | Test Script | Time | What You'll See |
|---|-------|-------------|------|-----------------|
| 1 | News Fetcher | `01_test_news_fetcher.py` | 30s | Articles from 6 sources |
| 2 | Entity Extractor | `02_test_entity_extractor.py` | 2-3 min | Tickers/sectors/themes extracted |
| 3 | Sector Classifier | `03_test_sector_classifier.py` | 10s | Tickers classified into sectors |
| 6 | Stock Analyst | `06_test_stock_analyst.py` | 2-3 min | Stock insights with SENTIMENT |
| 7 | Sentiment Scorer | `07_test_sentiment_scorer.py` | 5s | Quality-adjusted scores |
| 8 | Sector Analyst | `08_test_sector_analyst.py` | 10s | Sector-level aggregation |
| All | Full Pipeline | `run_all_tests.py` | 5-10 min | Complete workflow |

---

## 🚀 **How to Run**

### **Option 1: Test Individual Agents**

```bash
cd /Users/akhil/Desktop/dev/market-analyst

# Test News Fetcher (shows all 6 sources)
uv run python scripts/test_agents/01_test_news_fetcher.py

# Test Entity Extractor (shows LLM extraction)
uv run python scripts/test_agents/02_test_entity_extractor.py

# Test Stock Analyst (shows sentiment generation)
uv run python scripts/test_agents/06_test_stock_analyst.py

# Test Sentiment Scorer (shows quality adjustment)
uv run python scripts/test_agents/07_test_sentiment_scorer.py
```

### **Option 2: Run All Tests Sequentially**

```bash
uv run python scripts/test_agents/run_all_tests.py
```

This runs the complete pipeline and shows output from all 11 agents!

---

## 📊 **What Each Test Shows**

### **Test 1: News Fetcher** 📰

**Input:** API calls to 6 sources  
**Output:** Deduplicated articles

**Sample Output:**
```
✅ Total articles: 323

📊 By Source:
   • finnhub        : 100 articles
   • newsapi        : 100 articles
   • rss            :  70 articles
   • alpha_vantage  :  50 articles
   • reddit         :   3 articles
```

**What to look for:**
- ✅ Multiple sources working
- ✅ Good total count (200+)
- ✅ Variety of sources

---

### **Test 2: Entity Extractor** 🏷️

**Input:** Articles from Test 1  
**Output:** Tickers, sectors, themes

**Sample Output:**
```
✅ Articles processed: 50
✅ Entities extracted: 28

🏷️  Unique tickers: 18
   ['NVDA', 'AMD', 'MSFT', 'AAPL', 'GOOGL', ...]

Sample Entity:
   Tickers: ['NVDA']
   Sectors: ['Information Technology']
   Themes: ['AI infrastructure boom', 'GPU demand']
   Catalyst: earnings
   LLM Confidence: 0.95
```

**What to look for:**
- ✅ Extraction rate (30-60% is normal)
- ✅ Valid US tickers (not generic words)
- ✅ Relevant themes

---

### **Test 6: Stock Analyst** 📈

**Input:** Tickers + market data + catalysts  
**Output:** Stock insights with SENTIMENT

**Sample Output:**
```
Stock Insight:
   Ticker: NVDA
   Sentiment: 0.88 ← LLM GENERATED
   Confidence: 0.85 ← LLM GENERATED
   Reasoning: "NVIDIA's Q4 earnings beat expectations..."
   Price Impact: strong_positive
```

**What to look for:**
- ✅ Clear reasoning from LLM
- ✅ Sentiment matches article tone
- ✅ Confidence reflects data quality

---

### **Test 7: Sentiment Scorer** 💯

**Input:** Raw insights from Test 6  
**Output:** Quality-adjusted scores

**Sample Output:**
```
1. NVDA
   BEFORE:
   └─ Sentiment: 0.88
   └─ Confidence: 0.85
   
   AFTER:
   └─ Sentiment: 0.87
   └─ Confidence: 0.92 ← Boosted!
   
   Factors:
   └─ Source quality: 0.95 (Bloomberg)
   └─ Recency: 1.0 (2 hours old)
   └─ Cross-validation: 1.2 (3 sources)
   Impact: 📈 +0.07
```

**What to look for:**
- ✅ Good sources get boosted
- ✅ Bad sources get reduced
- ✅ Fresh news scores higher

---

### **Test 8: Sector Analyst** 🏢

**Input:** Quality-scored stock insights  
**Output:** Sector summaries

**Sample Output:**
```
1. Information Technology
   Avg Sentiment: 0.84
   Confidence: 0.88
   Outlook: BULLISH
   Key Drivers: ['AI infrastructure', 'GPU demand', 'Cloud CapEx']
   Top Stocks: ['MSFT', 'NVDA', 'AAPL']
```

**What to look for:**
- ✅ Market-cap weighted sentiment
- ✅ Reasonable driver themes
- ✅ Top stocks make sense

---

## 🎯 **Recommended Testing Flow**

### **Quick Check (5 minutes):**
```bash
# Test data collection
uv run python scripts/test_agents/01_test_news_fetcher.py

# Test LLM processing
uv run python scripts/test_agents/02_test_entity_extractor.py

# Done! You've verified the input pipeline
```

### **Deep Dive (20 minutes):**
```bash
# Run all tests
uv run python scripts/test_agents/run_all_tests.py
```

### **Full Production Test:**
```bash
# Run complete analysis
uv run python scripts/run_analysis.py
```

---

## 📊 **Success Criteria**

### **Agent 1 (News Fetcher):**
- ✅ At least 100 articles fetched
- ✅ Multiple sources working (3+)
- ✅ No major errors

### **Agent 2 (Entity Extractor):**
- ✅ 20-40 entities extracted
- ✅ Valid tickers (NVDA, not AI)
- ✅ Sectors match GICS

### **Agent 6 (Stock Analyst):**
- ✅ 10-20 insights generated
- ✅ Sentiment matches article tone
- ✅ Reasoning makes sense

### **Agent 7 (Sentiment Scorer):**
- ✅ Confidence adjusted based on sources
- ✅ Good sources boosted
- ✅ Bad sources reduced

---

## 🐛 **Common Issues**

### **No articles fetched:**
- Check API keys in `.env`
- Verify internet connection
- Check rate limits

### **No entities extracted:**
- Articles might not be stock-related
- LLM might be slow (deepseek-r1:8b takes time)
- Try with more articles

### **Low confidence scores:**
- Normal if sources are Reddit/unknown
- Good sources (Finnhub, Alpha Vantage) will score higher
- Wait for fresh news

---

## 📋 **Next Steps After Testing**

Once all agents work individually:

1. ✅ **Run full pipeline:** `uv run python scripts/run_analysis.py`
2. ✅ **Start API server:** `uv run uvicorn app.main:app --reload`
3. ✅ **Schedule regular runs:** Use cron or systemd
4. ✅ **Build frontend:** Create dashboard for insights

---

**Start with:** `uv run python scripts/test_agents/01_test_news_fetcher.py` 🚀

