"""
Test Agent 1: News Fetcher
Shows how articles are fetched and deduplicated from 6 sources
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb
from app.agents.news_fetcher import NewsFetcherAgent

async def test():
    print("\n" + "="*80)
    print("🧪 AGENT 1: NEWS FETCHER")
    print("="*80 + "\n")
    
    print("📋 What this agent does:")
    print("   • Fetches articles from 6 sources (NewsAPI, Finnhub, Alpha Vantage, RSS, FMP, Reddit)")
    print("   • Deduplicates by hash (title + source + date)")
    print("   • Stores in MongoDB\n")
    
    await connect_to_mongodb()
    
    agent = NewsFetcherAgent()
    state = {"metadata": {}, "errors": []}
    
    print("🔄 Running News Fetcher...\n")
    result = await agent.execute(state)
    
    articles = result.get("articles", [])
    
    print("="*80)
    print("📊 RESULTS")
    print("="*80 + "\n")
    
    print(f"✅ Total articles: {len(articles)}\n")
    
    # By source
    sources = {}
    for article in articles:
        source = article.get("source", "unknown")
        sources[source] = sources.get(source, 0) + 1
    
    print("📊 By Source:")
    for source, count in sorted(sources.items(), key=lambda x: -x[1]):
        print(f"   • {source:15s}: {count:3d} articles")
    
    print(f"\n📄 Sample Articles (first 3):\n")
    for i, article in enumerate(articles[:3], 1):
        print(f"{i}. {article.get('title', 'N/A')[:70]}")
        print(f"   Source: {article.get('source')}")
        print(f"   Published: {article.get('published_at')}")
        print()
    
    print("="*80)
    print("✅ Agent 1 Complete!")
    print(f"   Input: API calls")
    print(f"   Output: {len(articles)} unique articles")
    print("="*80 + "\n")
    
    await agent.close()
    await disconnect_from_mongodb()

if __name__ == "__main__":
    asyncio.run(test())

