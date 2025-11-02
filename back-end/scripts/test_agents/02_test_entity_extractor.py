"""
Test Agent 2: Entity Extractor
Shows how LLM extracts tickers, sectors, themes from articles
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb, get_collection
from app.agents.entity_extractor import EntityExtractorAgent

async def test():
    print("\n" + "="*80)
    print("🧪 AGENT 2: ENTITY EXTRACTOR")
    print("="*80 + "\n")
    
    print("📋 What this agent does:")
    print("   • Reads articles from MongoDB")
    print("   • Uses LLM (deepseek-r1:8b) to extract:")
    print("     - Stock tickers (e.g., NVDA, AAPL)")
    print("     - Sectors (e.g., Technology, Financials)")
    print("     - Themes (e.g., 'AI boom', 'earnings beat')")
    print("     - Catalyst type (earnings, merger, policy, etc.)")
    print("   • Validates tickers and sectors")
    print("   • Filters out generic words (AI, CEO, etc.)\n")
    
    await connect_to_mongodb()
    
    # Get articles from MongoDB
    articles_collection = get_collection("articles")
    cursor = articles_collection.find().limit(10)  # Test with 10 articles
    articles = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        articles.append(doc)
    
    print(f"📰 Testing with {len(articles)} articles from MongoDB\n")
    
    if not articles:
        print("❌ No articles found in MongoDB. Run Agent 1 first!\n")
        await disconnect_from_mongodb()
        return
    
    agent = EntityExtractorAgent()
    state = {"articles": articles, "metadata": {}, "errors": []}
    
    print("🔄 Running Entity Extractor (LLM processing, may take 1-2 min)...\n")
    result = await agent.execute(state)
    
    entities = result.get("entities", [])
    
    print("="*80)
    print("📊 RESULTS")
    print("="*80 + "\n")
    
    print(f"✅ Articles processed: {len(articles)}")
    print(f"✅ Entities extracted: {len(entities)}\n")
    
    # Show extraction rate
    extraction_rate = (len(entities) / len(articles) * 100) if articles else 0
    print(f"📈 Extraction rate: {extraction_rate:.0f}%")
    print(f"   ({len(articles) - len(entities)} articles had no valid tickers)\n")
    
    # Collect all tickers
    all_tickers = set()
    all_sectors = set()
    for entity in entities:
        all_tickers.update(entity.get("tickers", []))
        all_sectors.update(entity.get("sectors", []))
    
    print(f"🏷️  Unique tickers found: {len(all_tickers)}")
    print(f"   {list(all_tickers)[:10]}\n")
    
    print(f"🏢 Unique sectors found: {len(all_sectors)}")
    print(f"   {list(all_sectors)}\n")
    
    print("📄 Sample Entities (first 3):\n")
    for i, entity in enumerate(entities[:3], 1):
        print(f"{i}. Article: {entity.get('article_id', 'N/A')[:20]}...")
        print(f"   Tickers: {entity.get('tickers', [])}")
        print(f"   Sectors: {entity.get('sectors', [])}")
        print(f"   Themes: {entity.get('themes', [])}")
        print(f"   Catalyst: {entity.get('catalyst_type')}")
        print(f"   Confidence: {entity.get('extraction_confidence', 0):.2f}")
        print()
    
    print("="*80)
    print("✅ Agent 2 Complete!")
    print(f"   Input: {len(articles)} articles")
    print(f"   Output: {len(entities)} entities with {len(all_tickers)} unique tickers")
    print("="*80 + "\n")
    
    await disconnect_from_mongodb()

if __name__ == "__main__":
    asyncio.run(test())

