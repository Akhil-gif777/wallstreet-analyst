# ⚡ Quick Analysis Mode - Complete Guide

## ✅ Quick Analysis Now Default!

Your backend now supports **3 analysis modes** - **QUICK mode is now the default** for fast results!

---

## 🎯 Analysis Modes

### **⚡ QUICK Mode** (Default - 1-2 minutes)
```
Articles Fetched: 50
Stocks Analyzed: Top 15 (most mentioned)
LLM Calls: ~70-100
Duration: 1-2 minutes
```

**What you get:**
- ✅ Top headlines from all sources
- ✅ Most mentioned stocks with AI analysis
- ✅ Key market themes
- ✅ Sector overview
- ✅ Market regime detection

**Perfect for:** Daily quick checks, frequent updates, demo purposes

---

### **📊 STANDARD Mode** (Comprehensive - 5-10 minutes)
```
Articles Fetched: 300
Stocks Analyzed: Top 50
LLM Calls: ~350-400
Duration: 5-10 minutes
```

**What you get:**
- ✅ Everything from quick mode
- ✅ More stocks covered
- ✅ Deeper sector analysis
- ✅ More cross-validation
- ✅ Higher confidence scores

**Perfect for:** End of day analysis, weekly deep dives

---

### **🔬 DEEP Mode** (Maximum Coverage - 15-30 minutes)
```
Articles Fetched: 500
Stocks Analyzed: Top 100
LLM Calls: ~600-700
Duration: 15-30 minutes
```

**What you get:**
- ✅ Everything from standard mode
- ✅ Maximum stock coverage
- ✅ All sector nuances
- ✅ Historical comparisons
- ✅ Comprehensive market view

**Perfect for:** Weekend research, major market events, institutional reports

---

## 🚀 How to Use

### **API Call Examples**

#### **Quick Analysis** (Default)
```bash
curl -X POST http://localhost:8000/api/v1/analyze/run
# or explicitly:
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=quick"
```

#### **Standard Analysis**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=standard"
```

#### **Deep Analysis**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=deep"
```

---

## 📊 Detailed Comparison

| Feature | Quick | Standard | Deep |
|---------|-------|----------|------|
| **Duration** | 1-2 min | 5-10 min | 15-30 min |
| **Articles** | 50 | 300 | 500 |
| **Stocks with AI** | 15 | 50 | 100 |
| **LLM Calls** | ~70-100 | ~350-400 | ~600-700 |
| **Confidence Filter** | 70% | 60% | 50% |
| **Sectors Covered** | ~5-8 | ~8-11 | All |
| **Best For** | Quick checks | Daily analysis | Research |

---

## ⚙️ Configuration Details

### **Quick Mode:**
```python
{
  "mode": "quick",
  "max_articles": 50,
  "max_stocks_to_analyze": 15,
  "min_confidence_threshold": 0.7,
  "enable_deep_llm_analysis": true
}
```

### **Standard Mode:**
```python
{
  "mode": "standard",
  "max_articles": 300,
  "max_stocks_to_analyze": 50,
  "min_confidence_threshold": 0.6,
  "enable_deep_llm_analysis": true
}
```

### **Deep Mode:**
```python
{
  "mode": "deep",
  "max_articles": 500,
  "max_stocks_to_analyze": 100,
  "min_confidence_threshold": 0.5,
  "enable_deep_llm_analysis": true
}
```

---

## 🎨 Frontend Integration

### **Update RunAnalysis Button to Include Mode**

```typescript
// In MarketOverview.tsx or wherever you call the API

const [analysisMode, setAnalysisMode] = useState<'quick' | 'standard' | 'deep'>('quick');

const handleRunAnalysis = async () => {
  await fetch(`http://localhost:8000/api/v1/analyze/run?mode=${analysisMode}`, {
    method: 'POST'
  });
};

// Add mode selector in UI:
<Select value={analysisMode} onValueChange={setAnalysisMode}>
  <SelectItem value="quick">⚡ Quick (1-2 min)</SelectItem>
  <SelectItem value="standard">📊 Standard (5-10 min)</SelectItem>
  <SelectItem value="deep">🔬 Deep (15-30 min)</SelectItem>
</Select>
```

---

## 📈 What Each Mode Includes

### **All Modes Include:**
✅ Multi-source news aggregation (NewsAPI, FMP, Reddit)  
✅ AI-powered entity extraction  
✅ Sector classification  
✅ Stock market data  
✅ Individual stock AI analysis  
✅ Quality filtering with confidence scores  
✅ Sector aggregation  
✅ Market narrative generation  
✅ Final report with JSON + Markdown  

### **Quick Mode Optimizations:**
⚡ Fewer articles (50 vs 300)  
⚡ Top 15 stocks only (most mentioned)  
⚡ Stricter confidence filter (70% vs 60%)  
⚡ Same AI quality, faster runtime  

---

## 🎯 Smart Stock Selection (Quick Mode)

When in quick mode, the system analyzes the **most important stocks first**:

```python
# Stocks are sorted by:
1. Number of article mentions (high = more important)
2. Then we take top 15

# Example:
NVDA: 12 mentions → Analyzed ✅
AAPL: 8 mentions → Analyzed ✅
TSLA: 7 mentions → Analyzed ✅
...
AMD: 5 mentions → Analyzed ✅ (15th stock)
INTC: 3 mentions → Skipped (not in top 15)
```

**This ensures you get insights on the most relevant stocks!**

---

## 📊 Example Output Comparison

### **Quick Mode Output:**
```json
{
  "report_id": "report_2024-01-15_quick",
  "market_regime": "risk_on",
  "top_stock_insights": [
    // 10-15 stocks (most mentioned)
  ],
  "sector_rankings": [
    // 5-8 sectors
  ],
  "metadata": {
    "analysis_mode": "quick",
    "articles_processed": 48,
    "stocks_analyzed": 15,
    "duration_seconds": 95
  }
}
```

### **Standard Mode Output:**
```json
{
  "report_id": "report_2024-01-15_standard",
  "market_regime": "risk_on",
  "top_stock_insights": [
    // 30-50 stocks
  ],
  "sector_rankings": [
    // 8-11 sectors (all major sectors)
  ],
  "metadata": {
    "analysis_mode": "standard",
    "articles_processed": 287,
    "stocks_analyzed": 48,
    "duration_seconds": 542
  }
}
```

---

## 🧪 Test the Modes

```bash
# Test quick mode (default)
curl -X POST http://localhost:8000/api/v1/analyze/run

# Monitor status
curl http://localhost:8000/api/v1/analyze/status

# Should complete in ~1-2 minutes!
```

---

## ⚙️ Status Response Now Includes Mode

```json
{
  "is_running": false,
  "current_mode": null,
  "last_run": "2024-01-15T14:30:00",
  "last_result": "success",
  "last_mode": "quick"
}
```

**Frontend can show:** "Last analysis: Quick mode, 2 minutes ago"

---

## 🎯 Recommendation

**For MVP:**
- ✅ Use **QUICK mode** as default (1-2 min)
- ✅ Users get results fast
- ✅ Can run multiple times per day
- ✅ Still uses full AI analysis (just fewer stocks)

**Later:**
- Add mode selector in UI
- Let users choose based on their needs
- Pro users get unlimited deep analysis

---

## 📋 Files Modified

1. ✅ `back-end/app/models/analysis_config.py` - NEW - Mode configurations
2. ✅ `back-end/app/agents/graph.py` - Updated to accept mode parameter
3. ✅ `back-end/app/agents/news_fetcher.py` - Respects max_articles from config
4. ✅ `back-end/app/agents/stock_analyst.py` - Limits stocks to top N by mentions
5. ✅ `back-end/app/api/routes.py` - Added mode parameter to /analyze/run

---

## ✅ Summary

**Default is now QUICK mode:**
- ⚡ **1-2 minutes** (vs 5-10 minutes before)
- ✅ **50 articles** (vs 300)
- ✅ **Top 15 stocks** with full AI analysis
- ✅ **Still comprehensive** - all 11 agents run
- ✅ **High quality** - just focused on what matters most

**You can still run deeper analysis when needed:**
- 📊 Standard: `?mode=standard`
- 🔬 Deep: `?mode=deep`

**Your "Run Analysis" button will now complete in 1-2 minutes!** ⚡

---

## 🎊 Ready to Test!

```bash
# Start backend
cd back-end && uv run uvicorn app.main:app --reload

# Trigger quick analysis
curl -X POST http://localhost:8000/api/v1/analyze/run

# Watch it complete in ~1-2 minutes!
# Then check results:
curl http://localhost:8000/api/v1/reports/latest | jq
```

**Your analysis is now FAST by default!** ⚡🚀

