"""
Script to run a single market analysis
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.agents.graph import run_analysis
from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer()
    ]
)

logger = structlog.get_logger()


async def main():
    """Run analysis pipeline"""
    logger.info("Starting market analysis script")
    
    try:
        # Connect to database
        await connect_to_mongodb()
        logger.info("Connected to MongoDB")
        
        # Run analysis
        result = await run_analysis()
        
        # Print results
        final_report = result.get("final_report")
        
        if final_report:
            logger.info("Analysis complete!")
            logger.info(f"Report ID: {final_report.get('report_id')}")
            logger.info(f"Market Regime: {final_report.get('market_narrative', {}).get('market_regime')}")
            
            # Print markdown report
            markdown = final_report.get("markdown_report", "")
            if markdown:
                print("\n" + "="*80)
                print(markdown)
                print("="*80 + "\n")
        else:
            logger.warning("No report generated")
        
    except Exception as e:
        logger.error("Analysis failed", error=str(e), exc_info=True)
        
    finally:
        # Cleanup
        await disconnect_from_mongodb()
        logger.info("Disconnected from MongoDB")


if __name__ == "__main__":
    asyncio.run(main())

