"""
Debug Reddit authentication in detail
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
import praw


def test_reddit_detailed():
    """Detailed Reddit authentication test"""
    
    print("\n" + "="*80)
    print("🔬 REDDIT AUTHENTICATION DEBUG")
    print("="*80 + "\n")
    
    print("📋 Current Configuration:")
    print(f"   Client ID: {settings.reddit_client_id}")
    print(f"   Client Secret: {settings.reddit_client_secret[:10]}...{settings.reddit_client_secret[-5:]}")
    print(f"   Username: {settings.reddit_username}")
    print(f"   Password: {'*' * len(settings.reddit_password) if settings.reddit_password else 'NOT SET'}")
    print(f"   User Agent: {settings.reddit_user_agent}\n")
    
    if not settings.reddit_username:
        print("❌ ERROR: REDDIT_USERNAME not found in .env")
        print("\n   Make sure .env has:")
        print("   REDDIT_USERNAME=your_username")
        return
    
    if not settings.reddit_password:
        print("❌ ERROR: REDDIT_PASSWORD not found in .env")
        print("\n   Make sure .env has:")
        print("   REDDIT_PASSWORD=your_password")
        return
    
    print("🔑 Attempting authentication...\n")
    
    try:
        # Test with username/password
        reddit = praw.Reddit(
            client_id=settings.reddit_client_id,
            client_secret=settings.reddit_client_secret,
            username=settings.reddit_username,
            password=settings.reddit_password,
            user_agent=settings.reddit_user_agent
        )
        
        print("   Step 1: PRAW instance created ✅")
        
        # Try to access user info (this requires auth)
        print("   Step 2: Testing authentication...")
        user = reddit.user.me()
        print(f"   Step 3: Authenticated as: {user.name} ✅\n")
        
        # Try to fetch a post
        print("📡 Fetching from r/wallstreetbets...")
        subreddit = reddit.subreddit("wallstreetbets")
        
        posts = []
        for submission in subreddit.hot(limit=3):
            if not submission.stickied:
                posts.append(submission)
        
        if posts:
            print(f"✅ Successfully fetched {len(posts)} posts!\n")
            
            for i, post in enumerate(posts, 1):
                print(f"{i}. {post.title[:70]}")
                print(f"   👍 Score: {post.score} | 💬 Comments: {post.num_comments}")
            
            print("\n" + "="*80)
            print("🎉 REDDIT IS WORKING PERFECTLY!")
            print("="*80 + "\n")
            
        else:
            print("⚠️  No posts fetched (subreddit might be empty)")
        
    except praw.exceptions.OAuthException as e:
        print(f"❌ OAuth Error: {str(e)}\n")
        print("   This usually means:")
        print("   1. Wrong username or password")
        print("   2. Reddit account locked")
        print("   3. 2FA is enabled (PRAW doesn't support 2FA)")
        print("\n   Solutions:")
        print("   • Double-check username (should be 'Civil_Pepper7820', not email)")
        print("   • Verify password is correct")
        print("   • Disable 2FA at: https://www.reddit.com/prefs/update/")
        
    except praw.exceptions.ResponseException as e:
        print(f"❌ Response Error: {str(e)}\n")
        if "401" in str(e):
            print("   401 = Unauthorized")
            print("\n   Possible issues:")
            print("   1. App type mismatch")
            print("   2. Credentials incorrect")
            print("   3. App not approved/active")
            print("\n   Try this:")
            print("   • Go to: https://www.reddit.com/prefs/apps")
            print("   • Edit your 'Stock-analyst' app")
            print("   • Verify it's type: 'script'")
            print("   • Regenerate secret if needed")
        
    except Exception as e:
        print(f"❌ Unexpected Error: {str(e)}\n")
        print(f"   Error type: {type(e).__name__}")
    
    print()


if __name__ == "__main__":
    test_reddit_detailed()

