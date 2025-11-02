# 🧪 Individual Agent Testing

Test each of the 11 agents in isolation to understand their behavior.

## 📋 Test Order (Recommended)

Run these in sequence to see the data flow:

```bash
cd /Users/akhil/Desktop/dev/market-analyst

# 1. Test News Fetcher
uv run python scripts/test_agents/01_test_news_fetcher.py

# 2. Test Entity Extractor
uv run python scripts/test_agents/02_test_entity_extractor.py

# 3. Test Sector Classifier
uv run python scripts/test_agents/03_test_sector_classifier.py

# 4. Test Sector Mapper
uv run python scripts/test_agents/04_test_sector_mapper.py

# 5. Test Stock Data
uv run python scripts/test_agents/05_test_stock_data.py

# 6. Test Stock Analyst
uv run python scripts/test_agents/06_test_stock_analyst.py

# 7. Test Sentiment Scorer
uv run python scripts/test_agents/07_test_sentiment_scorer.py

# 8. Test Sector Analyst
uv run python scripts/test_agents/08_test_sector_analyst.py

# 9. Test Market Fusion
uv run python scripts/test_agents/09_test_market_fusion.py

# 10. Test Insight Aggregator
uv run python scripts/test_agents/10_test_insight_aggregator.py

# 11. Test Report Generator
uv run python scripts/test_agents/11_test_report_generator.py
```

## 🎯 What Each Test Shows

- **Clear input** - What data goes into the agent
- **Processing** - What the agent does
- **Clear output** - What comes out
- **Sample results** - Real examples
- **Success criteria** - How to know it's working

## ⏱️ Estimated Time

- Quick tests (1-5): ~30 seconds each
- LLM tests (2, 6, 7, 9): ~2-3 minutes each
- Total: ~15-20 minutes to test all 11 agents

