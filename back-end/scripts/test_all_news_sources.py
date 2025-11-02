"""
Test all 6 news sources individually
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.news_apis import (
    NewsAPIClient, FMPClient, RedditClient,
    FinnhubClient, AlphaVantageClient, RSSFeedClient
)
from app.config import settings
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(colors=True)
    ]
)

logger = structlog.get_logger()


async def test_all_sources():
    """Test all news sources"""
    
    print("\n" + "="*80)
    print("🧪 TESTING ALL 6 NEWS SOURCES")
    print("="*80 + "\n")
    
    results = {}
    
    # Test 1: NewsAPI
    print("1️⃣  Testing NewsAPI...")
    try:
        async with NewsAPIClient() as client:
            articles = await client.fetch_everything()
            results["NewsAPI"] = len(articles)
            print(f"   ✅ Fetched: {len(articles)} articles\n")
    except Exception as e:
        results["NewsAPI"] = 0
        print(f"   ❌ Failed: {str(e)}\n")
    
    # Test 2: Finnhub
    print("2️⃣  Testing Finnhub...")
    try:
        async with FinnhubClient() as client:
            articles = await client.fetch_market_news()
            results["Finnhub"] = len(articles)
            print(f"   ✅ Fetched: {len(articles)} articles")
            if articles:
                print(f"   Sample: {articles[0].get('headline', 'N/A')[:60]}\n")
            else:
                print()
    except Exception as e:
        results["Finnhub"] = 0
        print(f"   ❌ Failed: {str(e)}\n")
    
    # Test 3: Alpha Vantage
    print("3️⃣  Testing Alpha Vantage...")
    try:
        async with AlphaVantageClient() as client:
            articles = await client.fetch_news_sentiment()
            results["Alpha Vantage"] = len(articles)
            print(f"   ✅ Fetched: {len(articles)} articles")
            if articles:
                sample = articles[0]
                print(f"   Sample: {sample.get('title', 'N/A')[:60]}")
                print(f"   Sentiment: {sample.get('overall_sentiment_label', 'N/A')}\n")
            else:
                print()
    except Exception as e:
        results["Alpha Vantage"] = 0
        print(f"   ❌ Failed: {str(e)}\n")
    
    # Test 4: RSS Feeds
    print("4️⃣  Testing RSS Feeds...")
    try:
        async with RSSFeedClient() as client:
            articles = await client.fetch_all_feeds(limit_per_feed=20)
            results["RSS"] = len(articles)
            print(f"   ✅ Fetched: {len(articles)} articles from 6 feeds")
            if articles:
                print(f"   Sample: {articles[0].get('title', 'N/A')[:60]}\n")
            else:
                print()
    except Exception as e:
        results["RSS"] = 0
        print(f"   ❌ Failed: {str(e)}\n")
    
    # Test 5: FMP
    print("5️⃣  Testing Financial Modeling Prep...")
    try:
        async with FMPClient() as client:
            articles = await client.fetch_stock_news()
            results["FMP"] = len(articles)
            print(f"   ✅ Fetched: {len(articles)} articles\n")
    except Exception as e:
        results["FMP"] = 0
        print(f"   ❌ Failed: {str(e)}\n")
    
    # Test 6: Reddit
    print("6️⃣  Testing Reddit...")
    try:
        client = RedditClient()
        posts = await client.fetch_subreddit_posts(subreddit="wallstreetbets", limit=5)
        results["Reddit"] = len(posts)
        print(f"   ✅ Fetched: {len(posts)} posts")
        if posts:
            print(f"   Sample: {posts[0].get('title', 'N/A')[:60]}\n")
        else:
            print()
    except Exception as e:
        results["Reddit"] = 0
        print(f"   ❌ Failed: {str(e)}\n")
    
    # Summary
    print("="*80)
    print("📊 SUMMARY")
    print("="*80 + "\n")
    
    total_articles = sum(results.values())
    working_sources = sum(1 for v in results.values() if v > 0)
    
    print(f"Working sources: {working_sources}/6\n")
    
    for source, count in results.items():
        status = "✅" if count > 0 else "❌"
        print(f"{status} {source:15s}: {count:4d} articles")
    
    print(f"\n{'─'*80}")
    print(f"TOTAL:              {total_articles:4d} articles/day\n")
    
    if total_articles >= 200:
        print("🎉 EXCELLENT! You have comprehensive news coverage!")
    elif total_articles >= 100:
        print("✅ GOOD! Sufficient coverage for production use")
    elif total_articles >= 50:
        print("⚠️  OK: Basic coverage, consider adding more sources")
    else:
        print("❌ LIMITED: Need to fix more sources")
    
    print("\n" + "="*80)
    print("📋 NEXT STEPS")
    print("="*80 + "\n")
    
    if total_articles > 0:
        print("✅ Ready to run full analysis!")
        print("\n   Run: uv run python scripts/quick_test.py")
        print("   Or:  uv run python scripts/run_analysis.py")
    else:
        print("❌ Fix news sources first")
        print("   Check API keys in .env file")
    
    print()


if __name__ == "__main__":
    asyncio.run(test_all_sources())

