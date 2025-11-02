"""
Test Reddit authentication and fetching
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.news_apis import RedditClient
from app.config import settings


async def test_reddit():
    """Test Reddit client"""
    
    print("\n" + "="*80)
    print("🧪 TESTING REDDIT AUTHENTICATION")
    print("="*80 + "\n")
    
    # Show config (masked)
    print("📋 Configuration:")
    print(f"   Client ID: {settings.reddit_client_id[:15]}...")
    print(f"   Client Secret: {settings.reddit_client_secret[:15]}...")
    print(f"   Username: {settings.reddit_username if settings.reddit_username else '❌ NOT SET'}")
    print(f"   Password: {'✅ Set' if settings.reddit_password else '❌ NOT SET'}")
    print()
    
    if not settings.reddit_username or not settings.reddit_password:
        print("❌ ERROR: Reddit username or password not set in .env")
        print("\n   Add these to your .env file:")
        print("   REDDIT_USERNAME=your_reddit_username")
        print("   REDDIT_PASSWORD=your_reddit_password")
        return
    
    try:
        # Create Reddit client
        print("🔑 Initializing Reddit client with username/password auth...")
        client = RedditClient()
        
        print("✅ Client initialized\n")
        
        # Test fetching from wallstreetbets
        print("📡 Fetching from r/wallstreetbets (limit: 5 posts)...")
        posts = await client.fetch_subreddit_posts(
            subreddit="wallstreetbets",
            limit=5
        )
        
        if posts and len(posts) > 0:
            print(f"✅ Successfully fetched {len(posts)} posts!\n")
            
            print("📰 Sample Posts:\n")
            for i, post in enumerate(posts, 1):
                print(f"{i}. {post.get('title', 'N/A')[:70]}")
                print(f"   Score: {post.get('score', 0)} | Comments: {post.get('num_comments', 0)}")
                print(f"   Subreddit: r/{post.get('subreddit', 'N/A')}")
                print()
            
            print("="*80)
            print("✅ REDDIT IS WORKING PERFECTLY!")
            print("="*80 + "\n")
            
            print("📊 Reddit will now contribute:")
            print("   • Retail sentiment from r/wallstreetbets")
            print("   • Investment discussions from r/stocks, r/investing")
            print("   • ~50-100 posts per analysis run")
            print("   • Early trend detection")
            
        else:
            print("⚠️  No posts fetched (but no error)")
            print("   Possible causes:")
            print("   • Subreddit has no recent posts")
            print("   • Rate limiting")
            
    except Exception as e:
        print(f"❌ REDDIT TEST FAILED")
        print(f"\n   Error: {str(e)}")
        print("\n   Common issues:")
        print("   1. Wrong username (should be Reddit username, not email)")
        print("   2. Wrong password")
        print("   3. 2FA enabled (not supported by PRAW)")
        print("\n   Solutions:")
        print("   • Verify username at: https://www.reddit.com/settings/account")
        print("   • Try resetting password")
        print("   • Disable 2FA temporarily")
    
    print()


if __name__ == "__main__":
    asyncio.run(test_reddit())

