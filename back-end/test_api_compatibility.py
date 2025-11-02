#!/usr/bin/env python3
"""
Quick test script to verify API compatibility with frontend expectations
Run this after starting the backend to verify transformations work correctly
"""

import asyncio
import sys
from datetime import datetime
from app.api.response_models import (
    transform_market_report_to_response,
    transform_stock_insight_to_response,
    transform_sector_insight_to_response
)


def test_stock_insight_transformation():
    """Test StockInsight transformation"""
    print("Testing StockInsight transformation...")
    
    # Simulated database format
    db_insight = {
        "ticker": "NVDA",
        "sector": "Technology",
        "catalyst": "AI chip demand surge",
        "reasoning": "Strong earnings beat expectations...",
        "sentiment": 0.88,
        "micro_confidence": 0.93,
        "price_impact_estimate": "moderate_positive",
        "analysis_timestamp": datetime.utcnow()
    }
    
    # Transform
    transformed = transform_stock_insight_to_response(db_insight)
    result = transformed.model_dump()
    
    # Verify
    assert result["ticker"] == "NVDA"
    assert result["confidence"] == 0.93, "Should map micro_confidence -> confidence"
    assert result["price_impact"] == "positive", "Should normalize moderate_positive -> positive"
    assert isinstance(result["analysis_timestamp"], str), "Should convert datetime to string"
    
    print("✅ StockInsight transformation passed")
    return True


def test_market_report_transformation():
    """Test MarketReport transformation"""
    print("Testing MarketReport transformation...")
    
    # Simulated database format (nested)
    db_report = {
        "_id": "507f1f77bcf86cd799439011",
        "report_id": "report_2024-01-15_14-30-00",
        "report_date": datetime.utcnow(),
        "market_narrative": {
            "market_regime": "risk_on",
            "market_breadth": 0.73,
            "dominant_themes": ["AI infrastructure", "Rate cuts"],
            "sector_rankings": [
                {"sector": "Technology", "sentiment": 0.88, "stock_count": 12}
            ]
        },
        "top_stock_insights": [
            {
                "ticker": "NVDA",
                "sector": "Technology",
                "catalyst": "AI chip demand",
                "reasoning": "Strong earnings...",
                "sentiment": 0.92,
                "micro_confidence": 0.88,
                "price_impact_estimate": "moderate_positive"
            }
        ],
        "metadata": {
            "articles_fetched": 234,
            "total_insights": 47,
            "analysis_duration_seconds": 320
        }
    }
    
    # Transform
    transformed = transform_market_report_to_response(db_report)
    result = transformed.model_dump()
    
    # Verify flattened structure
    assert "market_narrative" not in result, "Should flatten market_narrative"
    assert result["market_regime"] == "risk_on", "Should extract market_regime to top level"
    assert result["market_breadth"] == 0.73, "Should extract market_breadth to top level"
    assert len(result["dominant_themes"]) == 2, "Should extract dominant_themes"
    
    # Verify sector rankings have trend
    assert "trend" in result["sector_rankings"][0], "Should add trend field"
    assert "rank" in result["sector_rankings"][0], "Should add rank field"
    
    # Verify stock insights are transformed
    stock = result["top_stock_insights"][0]
    assert stock["confidence"] == 0.88, "Should transform nested stock insights"
    assert stock["price_impact"] == "positive", "Should normalize price_impact"
    
    # Verify metadata
    assert result["metadata"]["articles_processed"] == 234
    
    print("✅ MarketReport transformation passed")
    return True


def test_sector_insight_transformation():
    """Test SectorInsight transformation"""
    print("Testing SectorInsight transformation...")
    
    # Simulated database format
    db_insight = {
        "sector": "Technology",
        "avg_sentiment": 0.85,
        "macro_confidence": 0.90,
        "stocks_analyzed": 12,
        "key_drivers": ["AI demand", "Cloud growth"],
        "top_stocks": [
            {"ticker": "NVDA", "contribution": 0.35},
            {"ticker": "AMD", "contribution": 0.18}
        ],
        "market_cap_weighted_return": 0.84,
        "analysis_timestamp": datetime.utcnow()
    }
    
    # Transform
    transformed = transform_sector_insight_to_response(db_insight)
    result = transformed.model_dump()
    
    # Verify
    assert result["sentiment"] == 0.85, "Should map avg_sentiment -> sentiment"
    assert result["aggregate_confidence"] == 0.90, "Should map macro_confidence"
    assert len(result["top_stocks"]) == 2, "Should extract top_stocks"
    assert result["top_stocks"][0] == "NVDA", "Should convert dict to string list"
    
    print("✅ SectorInsight transformation passed")
    return True


def main():
    """Run all tests"""
    print("="*60)
    print("API Compatibility Test Suite")
    print("="*60)
    print()
    
    tests = [
        test_stock_insight_transformation,
        test_market_report_transformation,
        test_sector_insight_transformation
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ {test.__name__} failed: {e}")
            failed += 1
    
    print()
    print("="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60)
    
    if failed == 0:
        print()
        print("🎉 All transformations working correctly!")
        print("✅ Backend is compatible with frontend expectations")
        print()
        print("Next steps:")
        print("1. Start backend: uv run uvicorn app.main:app --reload")
        print("2. Start frontend: npm run dev")
        print("3. Test integration in browser")
        return 0
    else:
        print()
        print("⚠️  Some transformations failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

