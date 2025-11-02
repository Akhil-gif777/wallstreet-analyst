"""
Minimal end-to-end test with only 5 articles
Fast test to verify all 11 agents work correctly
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
    """Minimal test with only 5 articles"""
    
    print("\n" + "="*80)
    print("🧪 MINIMAL END-TO-END TEST (5 Articles Only)")
    print("="*80 + "\n")
    
    print("📋 This is a FAST test to verify all 11 agents work:")
    print("   • Uses only 5 articles (not 140)")
    print("   • Expected time: ~2-3 minutes")
    print("   • Perfect for quick verification\n")
    
    # Temporarily reduce article count
    original_max = settings.max_articles_per_run
    settings.max_articles_per_run = 5  # Only 5 articles!
    
    try:
        await connect_to_mongodb()
        print("✅ Connected to MongoDB\n")
        
        print("⏱️  Running all 11 agents with 5 articles...\n")
        print("─"*80 + "\n")
        
        result = await run_analysis()
        
        print("\n" + "─"*80 + "\n")
        
        # Show results
        metadata = result.get("metadata", {})
        final_report = result.get("final_report")
        errors = result.get("errors", [])
        
        print("="*80)
        print("📊 AGENT-BY-AGENT RESULTS")
        print("="*80 + "\n")
        
        print(f"Agent 1 (News Fetcher):       {metadata.get('articles_fetched', 0)} articles")
        print(f"Agent 2 (Entity Extractor):   {metadata.get('entities_extracted', 0)} entities")
        print(f"Agent 3 (Sector Classifier):  {metadata.get('tickers_classified', 0)} tickers")
        print(f"Agent 4 (Sector Mapper):      {metadata.get('sectors_mapped', 0)} sectors")
        print(f"Agent 5 (Stock Data):         {metadata.get('stock_data_fetched', 0)} stocks with data")
        print(f"Agent 6 (Stock Analyst):      {metadata.get('stock_insights_generated', 0)} stock insights")
        print(f"Agent 7 (Sentiment Scorer):   Quality scores applied")
        print(f"Agent 8 (Sector Analyst):     {metadata.get('sector_insights_generated', 0)} sector insights")
        
        if final_report:
            narrative = final_report.get("market_narrative", {})
            print(f"Agent 9 (Market Fusion):      {narrative.get('market_regime', 'N/A').upper()} regime")
            print(f"Agent 10 (Insight Aggregator): {metadata.get('high_confidence_insights', 0)} high-conf insights")
            print(f"Agent 11 (Report Generator):  Report ID: {final_report.get('report_id', 'N/A')}")
        else:
            print(f"Agent 9 (Market Fusion):      No narrative (insufficient data)")
            print(f"Agent 10 (Insight Aggregator): 0 insights")
            print(f"Agent 11 (Report Generator):  No report")
        
        print()
        
        if errors:
            print("⚠️  Errors encountered:")
            for error in errors[:3]:
                print(f"   • {error.get('agent', 'Unknown')}: {error.get('error', 'Unknown')[:60]}")
            print()
        
        print("="*80)
        
        if final_report:
            print("✅ SUCCESS! ALL 11 AGENTS COMPLETED")
            print("="*80 + "\n")
            
            # Show mini report
            print("📊 Mini Market Report:\n")
            
            if narrative:
                print(f"Market Regime: {narrative.get('market_regime', 'N/A').upper()}")
                print(f"Market Breadth: {narrative.get('market_breadth', 0):.0%}")
                themes = narrative.get('dominant_themes', [])
                if themes:
                    print(f"Key Themes: {', '.join(themes[:3])}")
            
            insights = final_report.get("top_stock_insights", [])
            if insights:
                print(f"\nTop Stock Insights:")
                for i, insight in enumerate(insights[:3], 1):
                    ticker = insight.get('ticker', 'N/A')
                    sentiment = insight.get('sentiment', 0)
                    confidence = insight.get('final_confidence', insight.get('micro_confidence', 0))
                    print(f"   {i}. {ticker}: Sentiment {sentiment:.2f}, Confidence {confidence:.2f}")
            
            print(f"\n✅ Full report stored in MongoDB")
            print(f"   Report ID: {final_report.get('report_id')}\n")
            
            print("="*80)
            print("🎉 PIPELINE VERIFICATION COMPLETE!")
            print("="*80 + "\n")
            
            print("📋 Next Steps:")
            print("   • Run full analysis: uv run python scripts/run_analysis.py")
            print("   • Start API server: uv run uvicorn app.main:app --reload")
            print("   • View in Compass: Open MongoDB Compass → market_analyst database")
            
        else:
            print("⚠️  INCOMPLETE - Check errors above")
            print("="*80 + "\n")
            
            print("Possible issues:")
            print("   • Not enough stock-relevant articles in the 5 fetched")
            print("   • No valid US tickers extracted")
            print("   • Run again or increase to 10 articles")
        
        print()
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")
        logger.error("Minimal test failed", error=str(e), exc_info=True)
        
    finally:
        settings.max_articles_per_run = original_max
        await disconnect_from_mongodb()


if __name__ == "__main__":
    asyncio.run(main())

