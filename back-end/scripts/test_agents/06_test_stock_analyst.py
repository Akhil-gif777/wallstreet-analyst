"""
Test Agent 6: Stock Analyst (Micro Analysis)
Shows how LLM analyzes individual stocks with catalyst + market data
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb, get_collection
from app.agents.stock_analyst import StockAnalystAgent
from app.services.market_data import get_market_data_service

async def test():
    print("\n" + "="*80)
    print("🧪 AGENT 6: STOCK ANALYST (Micro Analysis)")
    print("="*80 + "\n")
    
    print("📋 What this agent does:")
    print("   • Takes stock data + entities + articles")
    print("   • For each ticker with a catalyst:")
    print("     - Sends to LLM for analysis")
    print("     - LLM reads catalyst + price/volume data")
    print("     - LLM generates:")
    print("       ✓ Reasoning (why the catalyst matters)")
    print("       ✓ Sentiment (-1.0 to +1.0)")
    print("       ✓ Confidence (0.0 to 1.0)")
    print("       ✓ Price impact estimate")
    print("   • This is where SENTIMENT is first generated!\n")
    
    await connect_to_mongodb()
    
    # Get required data
    entities_collection = get_collection("entities")
    entities_cursor = entities_collection.find().limit(50)
    entities = [doc async for doc in entities_cursor]
    
    articles_collection = get_collection("articles")
    articles_cursor = articles_collection.find().limit(50)
    articles = []
    async for doc in articles_cursor:
        doc["id"] = str(doc["_id"])
        articles.append(doc)
    
    # Collect all tickers from entities
    all_tickers = set()
    for entity in entities:
        all_tickers.update(entity.get("tickers", []))
    
    all_tickers = list(all_tickers)[:10]  # Limit to 10 for testing
    
    print(f"   • Tickers found in entities: {all_tickers}\n")
    
    # Fetch REAL stock data for these tickers
    print("📊 Fetching real stock data for tickers...\n")
    market_data_service = get_market_data_service()
    stock_data_dict = await market_data_service.fetch_multiple_stocks(all_tickers)
    
    # Convert to serializable format
    stock_data = {}
    for ticker, data in stock_data_dict.items():
        if data:
            stock_data[ticker] = data.model_dump()
    
    print(f"   • Stock data fetched: {len(stock_data)} tickers with data\n")
    
    # Mock classifications (would come from Agent 3)
    classifications = []
    for ticker in all_tickers:
        classifications.append({
            "ticker": ticker,
            "primary_sector": "Information Technology"
        })
    
    if not entities or not articles:
        print("❌ No data found. Run Agents 1 & 2 first!\n")
        await disconnect_from_mongodb()
        return
    
    print(f"📊 Final Input Summary:")
    print(f"   • Entities: {len(entities)}")
    print(f"   • Articles: {len(articles)}")
    print(f"   • Tickers with stock data: {len(stock_data)}")
    print(f"   • Classifications: {len(classifications)}\n")
    
    agent = StockAnalystAgent()
    state = {
        "entities": entities,
        "stock_data": stock_data,
        "sector_classifications": classifications,
        "articles": articles,
        "metadata": {},
        "errors": []
    }
    
    print("🔄 Running Stock Analyst (LLM reasoning, ~1-2 min)...\n")
    result = await agent.execute(state)
    
    insights = result.get("stock_insights", [])
    
    print("="*80)
    print("📊 RESULTS")
    print("="*80 + "\n")
    
    print(f"✅ Stock insights generated: {len(insights)}\n")
    
    if insights:
        print("📄 Sample Insights:\n")
        for i, insight in enumerate(insights[:3], 1):
            print(f"{i}. {insight.get('ticker')} - {insight.get('sector')}")
            print(f"   Catalyst: {insight.get('catalyst', 'N/A')[:60]}")
            print(f"   Reasoning: {insight.get('reasoning', 'N/A')[:100]}...")
            print(f"   Sentiment: {insight.get('sentiment', 0):.2f} (LLM generated)")
            print(f"   Confidence: {insight.get('micro_confidence', 0):.2f} (LLM generated)")
            print(f"   Price Impact: {insight.get('price_impact_estimate')}")
            print(f"   Related Stocks: {insight.get('related_stocks', [])}")
            print()
    
    print("="*80)
    print("✅ Agent 6 Complete!")
    print(f"   Input: {len(entities)} entities + stock data")
    print(f"   Output: {len(insights)} insights with RAW sentiment & confidence")
    print("\n   💡 Next: Agent 7 (Sentiment Scorer) will adjust these scores")
    print("="*80 + "\n")
    
    await disconnect_from_mongodb()

if __name__ == "__main__":
    asyncio.run(test())

