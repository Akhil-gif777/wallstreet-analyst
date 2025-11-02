# Market Analyst - Architecture Documentation

## 🏗️ Improved Architecture (v2.0)

### **Key Change: Early Quality Filtering**

The Sentiment Scorer now runs **BEFORE** Sector Analyst to ensure all downstream analysis uses quality-weighted data.

---

## 🔄 Complete Agent Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. NEWS FETCHER                                                  │
│    Input: API calls (NewsAPI, FMP, Reddit)                      │
│    Process: Fetch articles, deduplicate by hash                 │
│    Output: 212 unique articles → MongoDB                        │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. ENTITY EXTRACTOR                                              │
│    Input: 212 articles                                          │
│    Process: LLM extracts tickers, sectors, themes, catalysts    │
│    Output: 94 entities → MongoDB                                │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. SECTOR CLASSIFIER                                             │
│    Input: 94 entities                                           │
│    Process: Validate 45 unique tickers against GICS taxonomy    │
│    Output: 45 sector classifications                            │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 4. SECTOR MAPPER                                                 │
│    Input: 45 tickers across 8 sectors                           │
│    Process: Map sectors → related tickers + ETFs                │
│    Output: 8 sector mappings                                    │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. STOCK DATA                                                    │
│    Input: 45 tickers                                            │
│    Process: Fetch price, volume, fundamentals (yfinance/FMP)    │
│    Output: 42 successful stock data fetches                     │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 6. STOCK ANALYST (Micro Analysis)                               │
│    Input: 42 stocks + entities + articles                       │
│    Process: LLM analyzes each stock's catalyst impact           │
│    Output: 28 stock insights (RAW confidence: 0.75-0.90)        │
│            → MongoDB: stock_insights                            │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 9. SENTIMENT SCORER ⭐ MOVED HERE!                               │
│    Input: 28 stock insights (raw)                               │
│    Process:                                                      │
│      - Calculate source quality (Bloomberg=1.0, Reddit=0.6)     │
│      - Apply recency decay (24h=1.0, 48h=0.7, 72h+=0.4)        │
│      - Cross-validation boost (3+ sources = 1.2x)               │
│      - Adjust confidence: base × quality × recency × validation │
│    Output: 28 scored insights (FINAL confidence: 0.22-0.92)     │
│            Examples:                                             │
│            - NVDA: 0.85 → 0.75 (good sources, fresh)           │
│            - AMD: 0.80 → 0.85 (excellent sources)              │
│            - SCAM: 0.90 → 0.22 (poor source, old) ❌           │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 7. SECTOR ANALYST (Macro Analysis)                              │
│    Input: 28 scored insights (with final_confidence)            │
│    Process:                                                      │
│      - Filter: Remove insights with final_confidence < 0.6      │
│        • Before: 28 insights                                    │
│        • After: 24 insights (SCAM removed ✅)                   │
│      - Group by sector (quality insights only)                  │
│      - Calculate market-cap weighted sentiment using FINAL scores│
│      - Aggregate key drivers                                    │
│    Output: 8 sector insights (based on QUALITY data)            │
│            Technology: sentiment=0.75 (not inflated by SCAM)    │
│            → MongoDB: sector_insights                           │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 8. MARKET FUSION                                                 │
│    Input: 8 QUALITY-based sector insights                       │
│    Process:                                                      │
│      - Detect regime from sector distribution                   │
│      - Extract cross-sector themes                              │
│      - Rank sectors by strength                                 │
│      - Calculate market breadth                                 │
│      - LLM generates narrative from quality data                │
│    Output: 1 market narrative (ACCURATE, based on clean data)   │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 10. INSIGHT AGGREGATOR                                           │
│    Input: 24 quality stock insights + 8 sector insights         │
│    Process:                                                      │
│      - Deduplicate similar insights (>90% similar)              │
│      - Merge related insights (>75% similar)                    │
│      - Already filtered, so minimal additional filtering        │
│      - Categorize into confidence tiers                         │
│      - Rank within each tier                                    │
│    Output: Organized insights in 3 tiers                        │
│            - High confidence (≥0.85): 8 insights               │
│            - Emerging themes (0.70-0.85): 14 insights           │
│            - Watchlist (0.60-0.70): 2 insights                  │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 11. REPORT GENERATOR                                             │
│    Input: Organized insights + market narrative + sectors       │
│    Process: Format into JSON, Markdown, Table                   │
│    Output: Final report → MongoDB: market_reports               │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 **Key Improvements**

### **Before (Old Architecture):**
```
Stock Analyst → Sector Analyst → Market Fusion → Sentiment Scorer
                     ↓                ↓              ↓
              Uses RAW scores  Uses RAW scores  THEN adjusts
                     ↓                ↓              ↓
              Inflated by junk Inflated narrative Too late!
```

### **After (New Architecture):** ✅
```
Stock Analyst → Sentiment Scorer → Sector Analyst → Market Fusion
                     ↓                  ↓               ↓
              Adjusts EARLY      Uses QUALITY    Accurate narrative
                     ↓                  ↓               ↓
              Filters junk      Clean aggregation  Clean data
```

---

## 📊 **Data Flow with Quality Control**

```
Articles (212)
    ↓
Entities (94)
    ↓
Stock Insights (28 raw)
    ↓
SENTIMENT SCORER ⭐
    ├─ Quality Check: source, recency, cross-validation
    ├─ Adjust: 28 insights scored
    ├─ SCAM: 0.90 → 0.22 ❌
    └─ Output: 28 scored insights
    ↓
SECTOR ANALYST
    ├─ Filter: Remove confidence < 0.6
    ├─ SCAM removed (0.22 < 0.6) ✅
    ├─ Remaining: 24 quality insights
    ├─ Aggregate with QUALITY scores
    └─ Output: 8 accurate sector insights
    ↓
MARKET FUSION
    ├─ Input: 8 quality-based sectors
    ├─ Calculate regime from clean data
    ├─ Extract themes from reliable sources
    └─ Output: Accurate market narrative
```

---

## 🔑 **Critical Difference**

### **Technology Sector Example:**

**Old Architecture:**
```python
Tech stocks before scoring:
- NVDA: 0.85
- AMD: 0.80
- SCAM: 0.95  ← Looks good!

Sector aggregation:
avg_sentiment = (0.85 + 0.80 + 0.95) / 3 = 0.867 ❌ INFLATED

THEN Sentiment Scorer:
- SCAM: 0.95 → 0.22 (too late, sector already calculated)

Market narrative: "Technology strong at 0.867" ❌ WRONG
```

**New Architecture:**
```python
Tech stocks before scoring:
- NVDA: 0.85
- AMD: 0.80
- SCAM: 0.95

Sentiment Scorer FIRST:
- NVDA: 0.85 → 0.75
- AMD: 0.80 → 0.85
- SCAM: 0.95 → 0.22  ← Identified as junk!

Sector Analyst filters:
- SCAM removed (0.22 < 0.6)
- Only NVDA and AMD used

Sector aggregation:
avg_sentiment = (0.75 + 0.85) / 2 = 0.80 ✅ ACCURATE

Market narrative: "Technology moderate at 0.80" ✅ CORRECT
```

---

## 📈 **Benefits of New Architecture**

1. ✅ **Accurate Sector Aggregation** - Junk filtered before affecting sector scores
2. ✅ **Accurate Market Narrative** - Regime detection based on quality data
3. ✅ **Early Quality Control** - Bad insights never pollute downstream analysis
4. ✅ **Consistent Confidence** - Final scores used throughout
5. ✅ **Transparent Filtering** - Metadata shows how many insights filtered

---

## 🧪 **Testing the New Architecture**

Run the workflow and check logs:

```bash
uv run python scripts/run_analysis.py
```

Look for these log messages:

```
[info] Starting sentiment scorer agent
[info] Sentiment scoring complete stock_count=28
[info] Starting sector analyst agent (macro)
[info] Filtered insights for sector analysis total=28 quality=24 removed=4
[info] Analyzing sectors count=7
```

The `removed=4` tells you how many low-quality insights were filtered BEFORE sector analysis!

---

## 📝 **State Keys Reference**

| Agent | Input Keys | Output Keys |
|-------|------------|-------------|
| Stock Analyst | `stock_data`, `entities` | `stock_insights` (raw) |
| **Sentiment Scorer** | `stock_insights`, `articles` | `scored_stock_insights` (quality) |
| **Sector Analyst** | `scored_stock_insights`, `stock_data` | `sector_insights` (quality-based) |
| Market Fusion | `sector_insights` | `market_narrative` |
| Insight Aggregator | `scored_stock_insights`, `sector_insights` | `aggregated_insights` |
| Report Generator | `aggregated_insights`, `market_narrative` | `final_report` |

---

## 🎯 **Quality Filtering Happens in 2 Places Now**

1. **Sentiment Scorer** - Identifies quality (adjusts confidence)
2. **Sector Analyst** - Filters low quality (< 0.6) before aggregation
3. **Insight Aggregator** - Additional dedup & organization

This ensures **multi-layer quality control**!

