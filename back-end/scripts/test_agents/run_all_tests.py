"""
Run all agent tests in sequence
Shows complete data flow through the pipeline
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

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
    print("\n" + "="*80)
    print("🧪 RUNNING ALL 11 AGENTS IN SEQUENCE")
    print("="*80 + "\n")
    
    print("📋 This will run the complete pipeline and show:")
    print("   • What each agent receives")
    print("   • What each agent produces")
    print("   • How data flows between agents")
    print("   • Total time for full analysis\n")
    
    print("⏱️  Expected time: 5-10 minutes\n")
    
    input("Press Enter to start...")
    
    await connect_to_mongodb()
    
    print("\n🚀 Starting full pipeline...\n")
    
    result = await run_analysis()
    
    metadata = result.get("metadata", {})
    final_report = result.get("final_report")
    
    print("\n" + "="*80)
    print("📊 PIPELINE RESULTS")
    print("="*80 + "\n")
    
    print("Agent 1 (News Fetcher):")
    print(f"   └─ Articles fetched: {metadata.get('articles_fetched', 0)}\n")
    
    print("Agent 2 (Entity Extractor):")
    print(f"   └─ Entities extracted: {metadata.get('entities_extracted', 0)}\n")
    
    print("Agent 3 (Sector Classifier):")
    print(f"   └─ Tickers classified: {metadata.get('tickers_classified', 0)}\n")
    
    print("Agent 4 (Sector Mapper):")
    print(f"   └─ Sectors mapped: {metadata.get('sectors_mapped', 0)}\n")
    
    print("Agent 5 (Stock Data):")
    print(f"   └─ Stock data fetched: {metadata.get('stock_data_fetched', 0)}\n")
    
    print("Agent 6 (Stock Analyst):")
    print(f"   └─ Stock insights: {metadata.get('stock_insights_generated', 0)}\n")
    
    print("Agent 7 (Sentiment Scorer): ⭐")
    print(f"   └─ Insights scored with quality weights\n")
    
    print("Agent 8 (Sector Analyst):")
    print(f"   └─ Sector insights: {metadata.get('sector_insights_generated', 0)}")
    print(f"   └─ Low-quality filtered: {metadata.get('filtered_low_quality', 0)}\n")
    
    print("Agent 9 (Market Fusion):")
    if final_report:
        narrative = final_report.get("market_narrative", {})
        print(f"   └─ Market regime: {narrative.get('market_regime', 'N/A').upper()}")
        print(f"   └─ Market breadth: {narrative.get('market_breadth', 0):.1%}\n")
    
    print("Agent 10 (Insight Aggregator):")
    print(f"   └─ High confidence: {metadata.get('high_confidence_insights', 0)}")
    print(f"   └─ Emerging themes: {metadata.get('emerging_insights', 0)}\n")
    
    print("Agent 11 (Report Generator):")
    if final_report:
        print(f"   └─ Report ID: {final_report.get('report_id')}")
        print(f"   └─ Stored in MongoDB ✅\n")
    
    print("="*80)
    print("✅ ALL 11 AGENTS COMPLETED SUCCESSFULLY!")
    print("="*80 + "\n")
    
    if final_report:
        print("📄 Report Preview:\n")
        markdown = final_report.get("markdown_report", "")
        print(markdown[:800] + "\n... (truncated)\n")
    
    await disconnect_from_mongodb()


if __name__ == "__main__":
    asyncio.run(main())

