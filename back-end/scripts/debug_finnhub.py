"""
Debug Finnhub API response to see actual data structure
"""

import asyncio
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.news_apis import FinnhubClient
from app.config import settings


async def test_finnhub():
    print("\n" + "="*80)
    print("🔬 FINNHUB API DEBUG")
    print("="*80 + "\n")
    
    print(f"API Key: {settings.finnhub_api_key[:10]}...\n")
    
    async with FinnhubClient() as client:
        print("📡 Fetching 3 articles from Finnhub...\n")
        news = await client.fetch_market_news(limit=3)
        
        if news:
            print(f"✅ Fetched {len(news)} articles\n")
            
            print("="*80)
            print("RAW API RESPONSE STRUCTURE:")
            print("="*80 + "\n")
            
            for i, article in enumerate(news, 1):
                print(f"Article {i}:")
                print(json.dumps(article, indent=2, default=str))
                print("\n" + "-"*80 + "\n")
        else:
            print("❌ No articles fetched\n")


if __name__ == "__main__":
    asyncio.run(test_finnhub())

