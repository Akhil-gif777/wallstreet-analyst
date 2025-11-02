# 🧪 Testing Guide - Market Analyst Workflow

## 🎯 Three Testing Options

Choose based on how much time you have:

---

## ⚡ **Option 1: Quick Test** (2-3 minutes)

Test with **20 articles only** for fast validation:

```bash
cd /Users/akhil/Desktop/dev/market-analyst
uv run python scripts/quick_test.py
```

**What It Tests:**
- ✅ Full 11-agent pipeline
- ✅ New architecture (Sentiment Scorer → Sector Analyst)
- ✅ Quality filtering
- ✅ Limited scope (fast)

**Expected Output:**
```
📰 Articles fetched: 18-20
🏷️  Entities extracted: 8-15
📈 Tickers classified: 5-10
💹 Stock insights: 3-8
🏢 Sector insights: 2-5
🌐 Market regime: ROTATION/RISK_ON/MIXED
```

**Time:** ~2-3 minutes

---

## 🏃 **Option 2: Standard Test** (5-8 minutes)

Test with **150 articles** (configured in .env):

```bash
cd /Users/akhil/Desktop/dev/market-analyst
uv run python scripts/run_analysis.py
```

**What It Tests:**
- ✅ Full pipeline with realistic data volume
- ✅ All quality filtering
- ✅ Complete report generation

**Expected Output:**
```
📰 Articles: 100-150
🏷️  Entities: 40-70
📈 Tickers: 20-35
💹 Stock insights: 15-25
🏢 Sectors: 6-9
🎯 High confidence: 5-10
```

**Time:** ~5-8 minutes

---

## 🔬 **Option 3: API Test** (Production Test)

Test via FastAPI endpoints:

**Terminal 1 - Start Server:**
```bash
cd /Users/akhil/Desktop/dev/market-analyst
uv run uvicorn app.main:app --reload
```

**Terminal 2 - Test Endpoints:**
```bash
# Health check
curl http://localhost:8000/api/v1/health

# Trigger analysis (runs in background)
curl -X POST http://localhost:8000/api/v1/analyze/run

# Check status
watch -n 5 'curl -s http://localhost:8000/api/v1/analyze/status'

# Get report (after completion)
curl http://localhost:8000/api/v1/reports/latest | jq
```

**Time:** ~5-10 minutes + background processing

---

## 📊 **What You'll See**

### **Phase 1: News Fetching** (10-30 seconds)
```
[info] Starting news fetching agent
[info] Fetching from NewsAPI
[info] NewsAPI fetch completed count=98
[info] News aggregation completed total=98
[info] Deduplication complete original=98 unique=94
[info] Articles stored count=94
```

### **Phase 2: Entity Extraction** (1-2 minutes)
```
[info] Starting entity extractor agent
[debug] Sending Ollama request (for each article)
[debug] Ollama response received
[debug] Extracted entities tickers=['NVDA', 'AMD'] sectors=['Technology']
[info] Entity extraction complete count=45
```

### **Phase 3: Classification & Data** (30-60 seconds)
```
[info] Starting sector classifier agent
[info] Classification complete count=25
[info] Sector mapping complete count=7
[info] Fetching stock data count=25
[info] Stock data fetch complete successful=23
```

### **Phase 4: Analysis** (2-4 minutes)
```
[info] Starting stock analyst agent (micro)
[info] Stock analysis complete count=18

[info] Starting sentiment scorer agent ⭐ NEW POSITION
[info] Sentiment scoring complete stock_count=18

[info] Starting sector analyst agent (macro)
[info] Filtered insights total=18 quality=15 removed=3 ⭐ QUALITY FILTER
[info] Sector analysis complete count=7

[info] Starting market fusion agent
[info] Market fusion complete regime=rotation
```

### **Phase 5: Final Output** (5-10 seconds)
```
[info] Starting insight aggregator agent
[info] Insight aggregation complete high_confidence=6 emerging=9
[info] Report generation complete
```

---

## 🐛 **Troubleshooting**

### **Issue: Reddit 401 Error**

```
[error] Error fetching Reddit posts error='received 401 HTTP response'
```

**Fix Options:**

**A) Ignore it** (NewsAPI alone is sufficient for testing)

**B) Fix Reddit OAuth:**
```bash
# Reddit OAuth requires additional steps
# For now, disable Reddit in the code or just use NewsAPI
```

**The workflow will continue without Reddit!** ✅

---

### **Issue: FMP 403 Error**

```
[error] FMP request failed error="403, message='Forbidden'"
```

**Possible Causes:**
1. API key might have expired/rate limited
2. Free tier daily limit reached (250 calls/day)

**Fix:**
- Check FMP dashboard: https://site.financialmodelingprep.com/
- Verify API key is active
- Or just use NewsAPI + yfinance (sufficient for testing)

**The workflow will continue without FMP!** ✅

---

### **Issue: No Tickers Extracted**

```
[info] Entity extraction complete count=0
```

**Cause:** Articles might not be about US stocks (could be global news)

**Fix:**
- Use more specific NewsAPI query
- Run during US market hours (more US stock news)
- Or wait - next run will likely find more

---

### **Issue: Ollama Slow**

```
Taking 30+ seconds per article
```

**This is normal for deepseek-r1:8b!** It's a reasoning model.

**Speed Options:**
1. **Accept it** - Quality is worth the wait
2. **Use faster model:**
   ```env
   OLLAMA_MODEL=gemma3:latest  # 3x faster
   ```
3. **Reduce articles:**
   ```env
   MAX_ARTICLES_PER_RUN=50
   ```

---

## ✅ **Success Indicators**

You'll know it's working when you see:

1. ✅ **Articles fetched** (any number > 0)
2. ✅ **Entities extracted** (at least a few)
3. ✅ **Stock insights generated**
4. ✅ **This log line:**
   ```
   [info] Filtered insights total=X quality=Y removed=Z
   ```
   The `removed=Z` proves quality filtering is working!

5. ✅ **Final report generated**

---

## 📊 **Expected Timeline**

For **20 articles** (quick test):
```
News Fetch: 10s
Entity Extract: 60s (20 articles × 3s each)
Classification: 10s
Stock Data: 15s
Stock Analysis: 30s
Sentiment Scoring: 5s
Sector Analysis: 5s
Market Fusion: 10s
Aggregation: 2s
Report: 2s
─────────────
Total: ~2-3 minutes
```

For **150 articles** (full test):
```
Entity Extract: ~450s (150 × 3s)
Analysis: ~2-3 minutes
─────────────
Total: ~8-12 minutes
```

---

## 🚀 **Recommended Testing Flow**

```bash
# 1. Quick test first (validates everything works)
uv run python scripts/quick_test.py

# 2. If successful, run full analysis
uv run python scripts/run_analysis.py

# 3. Or use API for background processing
uv run uvicorn app.main:app --reload
# Then: curl -X POST http://localhost:8000/api/v1/analyze/run
```

---

## 💡 **Pro Tips**

1. **Run in background:**
   ```bash
   uv run python scripts/run_analysis.py > analysis.log 2>&1 &
   tail -f analysis.log
   ```

2. **Monitor progress:**
   ```bash
   # In another terminal
   mongosh market_analyst
   db.stock_insights.countDocuments()  # Watch count increase
   ```

3. **Test during market hours** (9:30 AM - 4 PM ET)
   - More stock news available
   - Better data quality

4. **First run might be slower**
   - Ollama model loads into memory
   - Subsequent runs are faster

---

## 📋 **Quick Start Commands**

**Copy and paste this:**

```bash
# Navigate to project
cd /Users/akhil/Desktop/dev/market-analyst

# Quick test (2-3 minutes)
uv run python scripts/quick_test.py

# If that works, run full analysis
# uv run python scripts/run_analysis.py
```

---

**Want me to help you run the quick test now?** It will take ~2-3 minutes and show you the complete workflow in action! 🚀
