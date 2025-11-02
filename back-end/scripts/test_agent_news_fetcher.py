"""
Test News Fetcher Agent in isolation
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb
from app.agents.news_fetcher import NewsFetcherAgent
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(colors=True)
    ]
)

logger = structlog.get_logger()


async def test_news_fetcher():
    """Test News Fetcher Agent"""
    
    print("\n" + "="*80)
    print("🧪 Testing News Fetcher Agent")
    print("="*80 + "\n")
    
    try:
        # Connect to MongoDB
        await connect_to_mongodb()
        print("✅ Connected to MongoDB\n")
        
        # Create agent
        agent = NewsFetcherAgent()
        
        print("📰 Fetching news from all sources...")
        print("   Sources: NewsAPI, Financial Modeling Prep, Reddit\n")
        
        # Create empty state
        state = {
            "metadata": {},
            "errors": []
        }
        
        # Execute agent
        result_state = await agent.execute(state)
        
        # Show results
        articles = result_state.get("articles", [])
        metadata = result_state.get("metadata", {})
        errors = result_state.get("errors", [])
        
        print("\n" + "="*80)
        print("📊 NEWS FETCHER RESULTS")
        print("="*80 + "\n")
        
        print(f"✅ Total articles fetched: {len(articles)}")
        print(f"📅 Fetch timestamp: {metadata.get('fetch_timestamp', 'N/A')}")
        
        if errors:
            print(f"\n⚠️  Errors encountered: {len(errors)}")
            for error in errors:
                print(f"   - {error.get('error', 'Unknown error')}")
        
        # Analyze articles by source
        print("\n📊 Articles by Source:")
        source_counts = {}
        for article in articles:
            source = article.get("source", "unknown")
            source_counts[source] = source_counts.get(source, 0) + 1
        
        for source, count in sorted(source_counts.items()):
            print(f"   • {source:15s}: {count:3d} articles")
        
        # Show sample articles
        print("\n📄 Sample Articles (first 5):\n")
        for i, article in enumerate(articles[:5], 1):
            print(f"{i}. {article.get('title', 'No title')[:70]}")
            print(f"   Source: {article.get('source', 'N/A')}")
            print(f"   Published: {article.get('published_at', 'N/A')}")
            print(f"   URL: {article.get('url', 'N/A')[:60]}")
            content_preview = article.get('content', '')[:100]
            print(f"   Content: {content_preview}...")
            print()
        
        # Check for issues
        print("="*80)
        print("🔍 DIAGNOSTIC CHECKS")
        print("="*80 + "\n")
        
        if len(articles) == 0:
            print("❌ ISSUE: No articles fetched!")
            print("\n   Possible causes:")
            print("   1. All API sources failed (check API keys)")
            print("   2. Network issues")
            print("   3. All articles were duplicates (unlikely on first run)")
            print("\n   Check the error logs above for details.")
            
        elif len(articles) < 10:
            print("⚠️  WARNING: Very few articles fetched")
            print(f"   Expected: 50-150, Got: {len(articles)}")
            print("\n   Possible causes:")
            print("   1. Some API sources failed (check errors above)")
            print("   2. NewsAPI rate limit reached (100/day)")
            print("   3. Limited news matching query")
            
        elif len(articles) >= 10 and len(articles) < 50:
            print("✅ OK: Articles fetched, but fewer than expected")
            print(f"   Got: {len(articles)} (expected 50-150)")
            print("   This is acceptable for testing!")
            
        else:
            print("✅ EXCELLENT: Good number of articles fetched!")
            print(f"   {len(articles)} articles is sufficient for analysis")
        
        # Check article quality
        print("\n🔍 Article Quality Check:\n")
        
        # Check for content
        articles_with_content = sum(1 for a in articles if len(a.get('content', '')) > 50)
        print(f"   • Articles with content: {articles_with_content}/{len(articles)}")
        
        # Check for recent articles
        recent_count = 0
        for article in articles:
            pub_date = article.get('published_at')
            if pub_date:
                if isinstance(pub_date, str):
                    pub_date = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                age_hours = (datetime.utcnow() - pub_date.replace(tzinfo=None)).total_seconds() / 3600
                if age_hours < 24:
                    recent_count += 1
        
        print(f"   • Recent articles (< 24h): {recent_count}/{len(articles)}")
        
        # Check for valid URLs
        articles_with_urls = sum(1 for a in articles if a.get('url'))
        print(f"   • Articles with URLs: {articles_with_urls}/{len(articles)}")
        
        print("\n" + "="*80)
        
        if len(articles) > 0:
            print("✅ News Fetcher Agent is working!")
            print("\n📋 Next: Test Entity Extractor")
            print("   Command: uv run python scripts/test_agent_entity_extractor.py")
        else:
            print("❌ News Fetcher Agent needs fixing")
            print("   Check API keys and network connection")
        
        print("="*80 + "\n")
        
        # Cleanup
        await agent.close()
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}\n")
        logger.error("News fetcher test failed", error=str(e), exc_info=True)
        
    finally:
        await disconnect_from_mongodb()


if __name__ == "__main__":
    asyncio.run(test_news_fetcher())

