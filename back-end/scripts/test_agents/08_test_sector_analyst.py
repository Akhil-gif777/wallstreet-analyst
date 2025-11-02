"""
Test Agent 8: Sector Analyst (Macro Analysis)
Shows how stock insights are aggregated into sector-level view
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb, get_collection
from app.agents.sector_analyst import SectorAnalystAgent

async def test():
    print("\n" + "="*80)
    print("🧪 AGENT 8: SECTOR ANALYST (Macro Analysis)")
    print("="*80 + "\n")
    
    print("📋 What this agent does:")
    print("   • Takes QUALITY-SCORED stock insights")
    print("   • Filters out low confidence (<0.6) BEFORE aggregation")
    print("   • Groups by sector")
    print("   • Calculates market-cap weighted sentiment")
    print("   • Removes outliers (>2 std dev)")
    print("   • Generates sector-level outlook\n")
    
    await connect_to_mongodb()
    
    # This agent needs scored insights from Agent 7
    # For testing, we'll use raw insights and mock the scoring
    insights_collection = get_collection("stock_insights")
    cursor = insights_collection.find()
    stock_insights = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        # Mock final scores
        doc["final_sentiment"] = doc.get("sentiment", 0)
        doc["final_confidence"] = doc.get("micro_confidence", 0.75)
        stock_insights.append(doc)
    
    # Mock scored format
    scored_insights = []
    for insight in stock_insights:
        scored_insights.append({
            "original_insight": insight,
            "final_sentiment": insight.get("final_sentiment"),
            "final_confidence": insight.get("final_confidence")
        })
    
    # Mock stock data
    stock_data = {}
    for insight in stock_insights:
        ticker = insight.get("ticker")
        if ticker:
            stock_data[ticker] = {
                "market_cap": 1000000000,
                "price_change_pct": 2.5
            }
    
    if not stock_insights:
        print("❌ No stock insights found. Run Agents 1-6 first!\n")
        await disconnect_from_mongodb()
        return
    
    print(f"📊 Input:")
    print(f"   • Stock insights: {len(stock_insights)}\n")
    
    agent = SectorAnalystAgent()
    state = {
        "scored_stock_insights": scored_insights,
        "stock_data": stock_data,
        "sector_mappings": [],
        "metadata": {},
        "errors": []
    }
    
    print("🔄 Running Sector Analyst...\n")
    result = await agent.execute(state)
    
    sector_insights = result.get("sector_insights", [])
    
    print("="*80)
    print("📊 RESULTS")
    print("="*80 + "\n")
    
    print(f"✅ Sector insights: {len(sector_insights)}\n")
    
    for i, sector in enumerate(sector_insights, 1):
        print(f"{i}. {sector.get('sector')}")
        print(f"   Avg Sentiment: {sector.get('avg_sentiment', 0):.2f}")
        print(f"   Confidence: {sector.get('macro_confidence', 0):.2f}")
        print(f"   Outlook: {sector.get('sector_outlook', 'N/A').upper()}")
        print(f"   Key Drivers: {sector.get('key_drivers', [])[:3]}")
        print(f"   Top Stocks: {[s.get('ticker') for s in sector.get('top_stocks', [])[:3]]}")
        print()
    
    print("="*80)
    print("✅ Agent 8 Complete!")
    print(f"   Input: {len(stock_insights)} stock insights")
    print(f"   Output: {len(sector_insights)} sector summaries")
    print("\n   💡 Next: Agent 9 (Market Fusion) creates market narrative")
    print("="*80 + "\n")
    
    await disconnect_from_mongodb()

if __name__ == "__main__":
    asyncio.run(test())

