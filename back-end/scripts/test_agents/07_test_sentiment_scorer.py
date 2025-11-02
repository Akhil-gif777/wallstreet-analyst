"""
Test Agent 7: Sentiment Scorer
Shows how raw scores are adjusted based on source quality, recency, and cross-validation
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb, get_collection
from app.agents.sentiment_scorer import SentimentScorerAgent

async def test():
    print("\n" + "="*80)
    print("🧪 AGENT 7: SENTIMENT SCORER")
    print("="*80 + "\n")
    
    print("📋 What this agent does:")
    print("   • Takes RAW insights from Stock Analyst")
    print("   • Adjusts confidence based on:")
    print("     ✓ Source quality (Bloomberg=1.0, Reddit=0.6)")
    print("     ✓ Recency (<24h=1.0, 48h=0.7, 72h+=0.4)")
    print("     ✓ Cross-validation (3+ sources=1.2x boost)")
    print("   • Slightly adjusts sentiment based on source quality")
    print("   • This is the KEY quality control step!\n")
    
    await connect_to_mongodb()
    
    # Get stock insights
    insights_collection = get_collection("stock_insights")
    cursor = insights_collection.find().limit(10)
    stock_insights = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        stock_insights.append(doc)
    
    # Get articles
    articles_collection = get_collection("articles")
    articles_cursor = articles_collection.find()
    articles = []
    async for doc in articles_cursor:
        doc["id"] = str(doc["_id"])
        articles.append(doc)
    
    if not stock_insights:
        print("❌ No stock insights found. Run Agents 1-6 first!\n")
        await disconnect_from_mongodb()
        return
    
    print(f"📊 Input data:")
    print(f"   • Stock insights: {len(stock_insights)}")
    print(f"   • Articles: {len(articles)}\n")
    
    agent = SentimentScorerAgent()
    state = {
        "stock_insights": stock_insights,
        "articles": articles,
        "metadata": {},
        "errors": []
    }
    
    print("🔄 Running Sentiment Scorer...\n")
    result = await agent.execute(state)
    
    scored_insights = result.get("scored_stock_insights", [])
    
    print("="*80)
    print("📊 RESULTS - BEFORE & AFTER SCORING")
    print("="*80 + "\n")
    
    for i, scored in enumerate(scored_insights[:5], 1):
        original = scored.get("original_insight", {})
        
        print(f"{i}. {original.get('ticker', 'N/A')}")
        print(f"   BEFORE:")
        print(f"   └─ Sentiment: {original.get('sentiment', 0):.2f}")
        print(f"   └─ Confidence: {original.get('micro_confidence', 0):.2f}")
        
        print(f"   AFTER:")
        print(f"   └─ Sentiment: {scored.get('final_sentiment', 0):.2f}")
        print(f"   └─ Confidence: {scored.get('final_confidence', 0):.2f}")
        
        breakdown = scored.get("score_breakdown", {})
        print(f"   Score Factors:")
        print(f"   └─ Source quality: {breakdown.get('source_weight', 0):.2f}")
        print(f"   └─ Recency decay: {breakdown.get('recency_decay', 0):.2f}")
        print(f"   └─ Cross-validation: {breakdown.get('cross_validation_boost', 0):.2f}")
        
        # Show impact
        conf_change = scored.get('final_confidence', 0) - original.get('micro_confidence', 0)
        symbol = "📈" if conf_change > 0 else "📉" if conf_change < 0 else "➡️"
        print(f"   Impact: {symbol} {conf_change:+.2f}")
        print()
    
    print("="*80)
    print("✅ Agent 7 Complete!")
    print(f"   Input: {len(stock_insights)} RAW insights")
    print(f"   Output: {len(scored_insights)} QUALITY-SCORED insights")
    print("\n   💡 Next: Agent 8 (Sector Analyst) uses these quality scores")
    print("="*80 + "\n")
    
    await disconnect_from_mongodb()

if __name__ == "__main__":
    asyncio.run(test())

