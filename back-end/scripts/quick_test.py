"""
Quick test with limited articles for faster validation
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb
from app.agents.graph import run_analysis
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(colors=True)
    ]
)

logger = structlog.get_logger()


async def main():
    """Quick test with limited scope"""
    
    print("\n" + "="*70)
    print("🧪 QUICK WORKFLOW TEST (Limited Articles)")
    print("="*70 + "\n")
    
    # Temporarily reduce article count for faster testing
    original_max = settings.max_articles_per_run
    settings.max_articles_per_run = 20  # Only 20 articles
    
    try:
        await connect_to_mongodb()
        print("✅ Connected to MongoDB\n")
        
        print("⏱️  Running analysis with 20 articles (should take ~2-3 minutes)...\n")
        
        result = await run_analysis()
        
        # Show results
        metadata = result.get("metadata", {})
        final_report = result.get("final_report")
        
        print("\n" + "="*70)
        print("📊 RESULTS")
        print("="*70 + "\n")
        
        print(f"📰 Articles fetched: {metadata.get('articles_fetched', 0)}")
        print(f"🏷️  Entities extracted: {metadata.get('entities_extracted', 0)}")
        print(f"📈 Tickers classified: {metadata.get('tickers_classified', 0)}")
        print(f"💹 Stock insights: {metadata.get('stock_insights_generated', 0)}")
        print(f"🏢 Sector insights: {metadata.get('sector_insights_generated', 0)}")
        
        if final_report:
            narrative = final_report.get("market_narrative", {})
            print(f"\n🌐 Market regime: {narrative.get('market_regime', 'N/A').upper()}")
            print(f"📊 Market breadth: {narrative.get('market_breadth', 0):.1%}")
            print(f"🎯 High confidence insights: {metadata.get('high_confidence_insights', 0)}")
            
            print("\n" + "="*70)
            print("✅ Quick test completed successfully!")
            print("="*70 + "\n")
            
            # Show top 3 insights
            top_insights = final_report.get("top_stock_insights", [])[:3]
            if top_insights:
                print("🏆 Top 3 Stock Insights:\n")
                for i, insight in enumerate(top_insights, 1):
                    ticker = insight.get("ticker", "N/A")
                    sentiment = insight.get("sentiment", 0)
                    confidence = insight.get("final_confidence", insight.get("micro_confidence", 0))
                    catalyst = insight.get("catalyst", "N/A")[:60]
                    
                    print(f"{i}. {ticker}")
                    print(f"   Catalyst: {catalyst}")
                    print(f"   Sentiment: {sentiment:.2f} | Confidence: {confidence:.0%}\n")
        else:
            print("\n⚠️  No report generated (might need more relevant articles)")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")
        logger.error("Quick test failed", error=str(e), exc_info=True)
        
    finally:
        settings.max_articles_per_run = original_max
        await disconnect_from_mongodb()


if __name__ == "__main__":
    asyncio.run(main())

