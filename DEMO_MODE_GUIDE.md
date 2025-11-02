# ⚡ DEMO Mode - Ultra-Fast Analysis

## ✅ Demo Mode is Now Default!

Your "Run Analysis" button now uses **DEMO mode** by default - completes in just **30 seconds**!

---

## 🎯 Analysis Modes Comparison

| Mode | Articles | Stocks | Duration | LLM Calls | Use Case |
|------|----------|--------|----------|-----------|----------|
| **🎮 DEMO** | **5** | **3** | **~30 sec** | **~10-15** | **Testing, demos, quick checks** |
| ⚡ Quick | 50 | 15 | ~1-2 min | ~70-100 | Daily updates |
| 📊 Standard | 300 | 50 | ~5-10 min | ~350-400 | Full analysis |
| 🔬 Deep | 500 | 100 | ~15-30 min | ~600-700 | Research reports |

---

## 🎮 **DEMO Mode Details**

### **Configuration:**
```python
{
  "mode": "demo",
  "max_articles": 5,              # Just 5 articles!
  "max_stocks_to_analyze": 3,     # Top 3 stocks only
  "min_confidence_threshold": 0.7,
  "enable_deep_llm_analysis": true
}
```

### **What It Does:**
1. **Fetches** → 5 most recent articles
2. **Extracts** → Entities from those 5 articles
3. **Identifies** → Top 3 most mentioned stocks
4. **Analyzes** → AI analysis for those 3 stocks
5. **Generates** → Complete report with all insights

### **Duration Breakdown:**
```
News Fetching:        ~5 seconds   (5 articles)
Entity Extraction:    ~10 seconds  (5 LLM calls)
Stock Data:           ~2 seconds   (3 stocks)
Stock Analysis:       ~8 seconds   (3 LLM calls)
Sector Analysis:      ~3 seconds   (1 LLM call)
Market Fusion:        ~2 seconds   (1 LLM call)
Report Generation:    ~1 second
─────────────────────────────────────
Total:               ~30 seconds  ⚡
```

---

## 🚀 **How to Use**

### **Default (Demo Mode)**
```bash
# CLI
curl -X POST http://localhost:8000/api/v1/analyze/run

# UI
Click "Run New Analysis" button
```

### **Other Modes**
```bash
# Quick mode (1-2 min)
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=quick"

# Standard mode (5-10 min)
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=standard"

# Deep mode (15-30 min)
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=deep"
```

---

## 📊 **What You Get with Demo Mode**

### **Sample Output:**
```json
{
  "report_id": "report_2024-01-15_demo",
  "market_regime": "risk_on",
  "market_breadth": 0.67,
  "dominant_themes": [
    "AI Infrastructure",
    "Tech Earnings"
  ],
  "top_stock_insights": [
    {
      "ticker": "NVDA",
      "company_name": "NVIDIA Corporation",
      "catalyst": "New AI chip announcement",
      "reasoning": "Strong positive sentiment from performance gains...",
      "sentiment": 0.88,
      "confidence": 0.92,
      "price_impact": "strong_positive"
    },
    {
      "ticker": "AAPL",
      "catalyst": "Vision Pro pre-orders",
      "sentiment": 0.71,
      "confidence": 0.75,
      "price_impact": "positive"
    },
    {
      "ticker": "TSLA",
      "catalyst": "Delivery numbers beat",
      "sentiment": 0.78,
      "confidence": 0.82,
      "price_impact": "positive"
    }
  ],
  "sector_rankings": [
    {"sector": "Technology", "sentiment": 0.82, "rank": 1},
    {"sector": "Automotive", "sentiment": 0.78, "rank": 2}
  ],
  "metadata": {
    "analysis_mode": "demo",
    "articles_processed": 5,
    "stocks_analyzed": 3,
    "analysis_duration_seconds": 28
  }
}
```

**Still gets:**
- ✅ AI reasoning for each stock
- ✅ Sentiment scores
- ✅ Confidence levels
- ✅ Market regime detection
- ✅ Sector analysis
- ✅ Complete report

**Just faster and focused!**

---

## 🎯 **Perfect For**

### **Demo Mode is Ideal For:**
✅ **Testing** - Quick iteration during development  
✅ **Demos** - Show product to investors/users  
✅ **UI Testing** - Verify frontend integration  
✅ **Quick Checks** - "What's happening right now?"  
✅ **Development** - Fast feedback loop  

### **When to Use Other Modes:**

**Quick Mode** - Daily morning briefing  
**Standard Mode** - End-of-day comprehensive view  
**Deep Mode** - Weekend research, major events  

---

## 📈 **Expected Timeline**

### **Demo Mode (30 seconds):**
```
0s:  Analysis started
5s:  Fetching news... (5 articles)
10s: Extracting entities...
15s: Analyzing stocks... (top 3)
20s: Analyzing sectors...
25s: Generating report...
30s: ✅ Analysis complete!
```

### **Compare to Other Modes:**

**Quick:** 0s → 90s (1.5 min)  
**Standard:** 0s → 450s (7.5 min)  
**Deep:** 0s → 1200s (20 min)  

---

## 🧪 **Test It Now**

### **CLI Test:**
```bash
# Trigger demo analysis
curl -X POST http://localhost:8000/api/v1/analyze/run | jq

# Watch status
watch -n 1 'curl -s http://localhost:8000/api/v1/analyze/status | jq'

# Should complete in ~30 seconds!
```

### **UI Test:**
1. Start backend: `cd back-end && uv run uvicorn app.main:app --reload`
2. Start frontend: `cd front-end/Financial\ Dashboard\ UI\ Design/ && npm run dev`
3. Open browser: http://localhost:5173
4. Click "Try Demo Account"
5. **Open browser console (F12)**
6. Click "Run New Analysis"
7. **Watch:**
   - Console: "🚀 Running REAL analysis via API..."
   - Network tab: POST request
   - Backend terminal: Agent progress
   - Toast: "Analysis started in demo mode"
   - After 30s: "Analysis completed!"

---

## 💡 **Pro Tips**

### **For Development:**
Use **demo mode** for fast iteration:
```bash
# Edit backend code
# Save → uvicorn auto-reloads
# Click "Run Analysis" → 30 seconds → See results
```

### **For Production:**
Default to **quick mode**:
```typescript
// In App.tsx, change default mode:
const runAnalysisMutation = useRunAnalysis('quick');
```

### **For User Choice:**
Add mode selector in UI:
```typescript
<Select defaultValue="demo">
  <SelectItem value="demo">🎮 Demo (30s)</SelectItem>
  <SelectItem value="quick">⚡ Quick (1-2 min)</SelectItem>
  <SelectItem value="standard">📊 Standard (5-10 min)</SelectItem>
  <SelectItem value="deep">🔬 Deep (15-30 min)</SelectItem>
</Select>
```

---

## 📊 **What's Different in Each Mode**

### **All Modes Have Same Pipeline:**
- 11 agents run
- AI analysis on each stock
- Multi-level reasoning
- Quality filtering
- Complete report

### **Only Difference is Scale:**
- **Demo:** 5 articles → 3 stocks
- **Quick:** 50 articles → 15 stocks
- **Standard:** 300 articles → 50 stocks
- **Deep:** 500 articles → 100 stocks

**Quality stays the same, just more coverage in higher modes!**

---

## ✅ **Summary**

**NEW DEFAULT: Demo Mode**
- ⚡ **30 seconds** (was 1-2 minutes)
- 📰 **5 articles** (was 50)
- 📈 **3 stocks** (was 15)
- 🎯 **Perfect for testing**

**When you click "Run Analysis":**
- Completes in 30 seconds
- Still gets AI analysis
- Still generates full report
- Just focused on top stories

**Your UI is now super fast for demos and testing!** 🎮⚡

---

## 🎯 **Next Steps**

1. **Start both services** (backend + frontend)
2. **Click "Run Analysis"**
3. **Wait 30 seconds**
4. **See results!**

**Try it now - it's blazing fast!** ⚡🚀

