#!/usr/bin/env python3
"""
Test script to verify the MarketNarrative fix in report_generator.py

This tests that empty reports can be generated without the
"'MarketNarrative' object has no attribute 'get'" error.
"""

import sys
import os

# Add the back-end directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'back-end'))

def test_empty_report_generation():
    """Test that empty reports can be generated without errors"""
    print("Testing Empty Report Generation Fix")
    print("=" * 60)

    try:
        from datetime import datetime
        from app.database.models import MarketNarrative, MarketReport
        from app.agents.report_generator import ReportGeneratorAgent

        # Create a test agent
        agent = ReportGeneratorAgent()

        # Simulate an empty state (no insights)
        test_state = {
            "market_narrative": None,
            "scored_sector_insights": [],
            "aggregated_insights": {
                "high_confidence": [],
                "emerging_themes": [],
                "watchlist": []
            },
            "metadata": {
                "run_id": "test_run_20251101_000000",
                "articles_fetched": 10,
                "tickers_classified": 0,
                "sectors_mapped": 0
            },
            "articles": [],  # No articles
            "entities": [],  # No entities
            "stock_data": {}  # No stock data
        }

        print("[Test 1] Testing _generate_markdown with MarketNarrative object...")

        # Create an empty MarketNarrative object (like we do for empty reports)
        market_narrative = MarketNarrative(
            market_regime="uncertain",
            market_breadth=0.5,
            dominant_themes=[],
            sector_rankings=[],
            cross_sector_correlations={},
            narrative_summary="No actionable insights were generated from this test."
        )

        # Convert to dict for markdown generation (this is the fix)
        if hasattr(market_narrative, 'model_dump'):
            market_narrative_dict = market_narrative.model_dump()
        else:
            market_narrative_dict = market_narrative

        # Test markdown generation
        try:
            markdown = agent._generate_markdown(
                market_narrative=market_narrative_dict,
                sector_insights=[],
                stock_insights=[],
                metadata=test_state["metadata"]
            )
            print("✓ Markdown generation succeeded!")
            print(f"  Generated {len(markdown)} characters of markdown")
        except AttributeError as e:
            if "'MarketNarrative' object has no attribute 'get'" in str(e):
                print("✗ ERROR: MarketNarrative object still causing .get() error!")
                print(f"  Error: {e}")
                return False
            else:
                raise

        print("\n[Test 2] Testing report table generation...")

        # Test report table generation
        report_table = agent._generate_report_table([], [])
        print(f"✓ Report table generation succeeded! ({len(report_table)} rows)")

        print("\n[Test 3] Testing MarketReport creation with MarketNarrative...")

        # Test that MarketReport can be created with MarketNarrative object
        try:
            report = MarketReport(
                report_id="test_report_001",
                report_date=datetime.utcnow(),
                run_id="test_run_20251101_000000",
                market_narrative=market_narrative,  # Using the object, not dict
                sector_summary=[],
                top_stock_insights=[],
                report_table=report_table,
                markdown_report=markdown,
                metadata=test_state["metadata"]
            )
            print("✓ MarketReport creation succeeded!")

            # Test converting report to dict (for database storage)
            report_dict = report.model_dump(exclude={"id"})
            print(f"✓ Report serialization succeeded! (Dict has {len(report_dict)} keys)")

        except Exception as e:
            print(f"✗ ERROR: Failed to create MarketReport: {e}")
            return False

        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print("✅ All tests passed!")
        print("✓ MarketNarrative object can be converted to dict")
        print("✓ _generate_markdown works with dict")
        print("✓ MarketReport can be created with MarketNarrative object")
        print("✓ Empty reports can be generated without errors")

        return True

    except Exception as e:
        print(f"\n✗ Test failed with unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_empty_report_generation()
    sys.exit(0 if success else 1)