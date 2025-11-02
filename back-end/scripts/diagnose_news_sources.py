"""
Diagnostic script to test each news source individually
"""

import asyncio
import sys
from pathlib import Path
import aiohttp
import praw

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings


async def test_newsapi():
    """Test NewsAPI directly"""
    print("="*80)
    print("1️⃣  TESTING NEWSAPI")
    print("="*80 + "\n")
    
    api_key = settings.news_api_key
    print(f"API Key: {api_key[:20]}...{api_key[-10:]}")
    
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": "\"stock price\" OR \"earnings\" OR \"Wall Street\"",
        "pageSize": 5,
        "apiKey": api_key
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                status = response.status
                data = await response.json()
                
                if status == 200:
                    articles = data.get("articles", [])
                    print(f"✅ Status: {status}")
                    print(f"✅ Articles fetched: {len(articles)}")
                    print(f"\n📰 Sample titles:")
                    for i, article in enumerate(articles[:3], 1):
                        print(f"   {i}. {article.get('title', 'N/A')[:70]}")
                    print(f"\n✅ NewsAPI is WORKING\n")
                    return True
                else:
                    print(f"❌ Status: {status}")
                    print(f"❌ Error: {data.get('message', 'Unknown error')}")
                    print(f"\n❌ NewsAPI FAILED\n")
                    return False
                    
    except Exception as e:
        print(f"❌ Exception: {str(e)}\n")
        return False


async def test_fmp():
    """Test Financial Modeling Prep directly"""
    print("="*80)
    print("2️⃣  TESTING FINANCIAL MODELING PREP (FMP)")
    print("="*80 + "\n")
    
    api_key = settings.fmp_api_key
    print(f"API Key: {api_key[:20]}...{api_key[-10:]}")
    
    url = "https://financialmodelingprep.com/api/v3/stock_news"
    params = {
        "limit": 5,
        "apikey": api_key
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                status = response.status
                
                if status == 200:
                    articles = await response.json()
                    print(f"✅ Status: {status}")
                    print(f"✅ Articles fetched: {len(articles)}")
                    print(f"\n📰 Sample titles:")
                    for i, article in enumerate(articles[:3], 1):
                        print(f"   {i}. {article.get('title', 'N/A')[:70]}")
                    print(f"\n✅ FMP is WORKING\n")
                    return True
                elif status == 403:
                    print(f"❌ Status: 403 Forbidden")
                    print(f"\n   Possible causes:")
                    print(f"   1. API key is invalid or expired")
                    print(f"   2. Rate limit exceeded (250 calls/day)")
                    print(f"   3. Account not verified")
                    print(f"\n   Solutions:")
                    print(f"   • Check account: https://site.financialmodelingprep.com/developer/docs/")
                    print(f"   • Regenerate API key")
                    print(f"   • Verify email if needed")
                    print(f"\n❌ FMP FAILED\n")
                    return False
                else:
                    print(f"❌ Status: {status}")
                    data = await response.text()
                    print(f"❌ Response: {data[:200]}")
                    print(f"\n❌ FMP FAILED\n")
                    return False
                    
    except Exception as e:
        print(f"❌ Exception: {str(e)}\n")
        return False


def test_reddit_sync():
    """Test Reddit directly (synchronous)"""
    print("="*80)
    print("3️⃣  TESTING REDDIT")
    print("="*80 + "\n")
    
    client_id = settings.reddit_client_id
    client_secret = settings.reddit_client_secret
    username = settings.reddit_username
    password = settings.reddit_password
    
    print(f"Client ID: {client_id[:10]}...{client_id[-5:]}")
    print(f"Username configured: {'✅ Yes' if username else '❌ No'}")
    print(f"Password configured: {'✅ Yes' if password else '❌ No'}\n")
    
    try:
        if username and password:
            print("🔑 Using username/password authentication...")
            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                username=username,
                password=password,
                user_agent=settings.reddit_user_agent
            )
        else:
            print("🔑 Using client credentials only (may fail)...")
            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=settings.reddit_user_agent
            )
            reddit.read_only = True
        
        # Try to fetch posts
        subreddit = reddit.subreddit("wallstreetbets")
        posts = list(subreddit.hot(limit=3))
        
        print(f"✅ Posts fetched: {len(posts)}")
        print(f"\n📰 Sample posts:")
        for i, post in enumerate(posts, 1):
            print(f"   {i}. {post.title[:70]}")
        print(f"\n✅ Reddit is WORKING\n")
        return True
        
    except praw.exceptions.ResponseException as e:
        print(f"❌ Reddit API Error: {str(e)}")
        if "401" in str(e):
            print(f"\n   🔑 Authentication failed!")
            print(f"\n   Your app type is 'personal use script' which requires:")
            print(f"   • Reddit username")
            print(f"   • Reddit password")
            print(f"\n   Add to .env:")
            print(f"   REDDIT_USERNAME=your_reddit_username")
            print(f"   REDDIT_PASSWORD=your_reddit_password")
        print(f"\n❌ Reddit FAILED\n")
        return False
        
    except Exception as e:
        print(f"❌ Exception: {str(e)}\n")
        return False


async def main():
    """Run all diagnostics"""
    print("\n" + "="*80)
    print("🔬 NEWS SOURCE DIAGNOSTICS")
    print("="*80 + "\n")
    
    print("This will test each news source individually to identify issues.\n")
    
    # Test each source
    newsapi_ok = await test_newsapi()
    fmp_ok = await test_fmp()
    reddit_ok = await asyncio.get_event_loop().run_in_executor(None, test_reddit_sync)
    
    # Summary
    print("="*80)
    print("📊 SUMMARY")
    print("="*80 + "\n")
    
    total_sources = 3
    working_sources = sum([newsapi_ok, fmp_ok, reddit_ok])
    
    print(f"Working sources: {working_sources}/{total_sources}\n")
    
    print(f"{'✅' if newsapi_ok else '❌'} NewsAPI")
    print(f"{'✅' if fmp_ok else '❌'} Financial Modeling Prep")
    print(f"{'✅' if reddit_ok else '❌'} Reddit")
    
    print("\n" + "="*80)
    print("💡 RECOMMENDATIONS")
    print("="*80 + "\n")
    
    if working_sources == 0:
        print("❌ CRITICAL: No sources working!")
        print("   • Fix NewsAPI first (essential)")
        print("   • Check API keys and network")
        
    elif working_sources == 1:
        print("⚠️  LIMITED: Only 1 source working")
        print("   • System will work but with limited data")
        print(f"   • Expected: ~20-30 articles/day")
        print(f"   • Expected: ~10-15 stock insights")
        print("\n   Recommendations:")
        if not fmp_ok:
            print("   • Fix FMP: Check API key at https://site.financialmodelingprep.com/")
        if not reddit_ok:
            print("   • Fix Reddit: Add REDDIT_USERNAME and REDDIT_PASSWORD to .env")
        print("\n   ✅ OK for testing, but fix for production")
        
    elif working_sources == 2:
        print("✅ GOOD: 2 sources working")
        print("   • System will work well")
        print(f"   • Expected: ~100-150 articles/day")
        print(f"   • Expected: ~20-35 stock insights")
        print("\n   ✅ Sufficient for production use!")
        
    else:
        print("✅ EXCELLENT: All sources working!")
        print("   • Full data coverage")
        print(f"   • Expected: ~200-300 articles/day")
        print(f"   • Expected: ~30-50 stock insights")
        print("\n   ✅ Optimal configuration!")
    
    print("\n" + "="*80 + "\n")
    
    if newsapi_ok:
        print("🎯 NEXT STEP: Run the pipeline")
        print("   cd /Users/akhil/Desktop/dev/market-analyst")
        print("   uv run python scripts/quick_test.py")
        print("\n   NewsAPI alone is sufficient for testing!")
    else:
        print("🔧 NEXT STEP: Fix NewsAPI")
        print("   Verify your API key is valid")


if __name__ == "__main__":
    asyncio.run(main())

