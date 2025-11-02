"""
Create a test market report with tier information to verify UI
"""
import pymongo
from datetime import datetime, UTC
from bson import ObjectId

# Connect to MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["market_analyst"]

# Create test report with tier information
report = {
    "_id": ObjectId(),
    "report_id": f"run_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}",
    "report_date": datetime.now(UTC),
    "run_id": f"run_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}",
    "market_narrative": {
        "market_regime": "risk_on",
        "market_breadth": 0.67,
        "dominant_themes": ["AI Growth", "Tech Rally", "Earnings Beat"],
        "sector_rankings": [
            {"sector": "Technology", "sentiment": 0.75, "aggregate_score": 0.75, "stock_count": 3, "rank": 1},
            {"sector": "Healthcare", "sentiment": 0.55, "aggregate_score": 0.55, "stock_count": 2, "rank": 2},
        ],
    },
    "top_stock_insights": [
        {
            "ticker": "NVDA",
            "company_name": "NVIDIA Corporation",
            "sector": "Technology",
            "catalyst": "Strong AI chip demand driving revenue growth",
            "reasoning": "NVIDIA continues to dominate the AI chip market with record-breaking earnings.",
            "sentiment": 0.88,
            "confidence": 0.85,
            "micro_confidence": 0.85,
            "final_confidence": 0.90,
            "price_impact": "strong_positive",
            "analysis_timestamp": datetime.now(UTC),
        },
        {
            "ticker": "AAPL",
            "company_name": "Apple Inc.",
            "sector": "Technology",
            "catalyst": "New iPhone sales exceeding expectations",
            "reasoning": "iPhone 15 sales are outperforming initial estimates across all regions.",
            "sentiment": 0.75,
            "confidence": 0.80,
            "micro_confidence": 0.80,
            "final_confidence": 0.87,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC),
        },
        {
            "ticker": "MSFT",
            "company_name": "Microsoft Corporation",
            "sector": "Technology",
            "catalyst": "Azure cloud growth accelerating",
            "reasoning": "Microsoft Azure continues to gain market share with strong enterprise adoption.",
            "sentiment": 0.80,
            "confidence": 0.82,
            "micro_confidence": 0.82,
            "final_confidence": 0.86,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC),
        },
        {
            "ticker": "TSLA",
            "company_name": "Tesla Inc.",
            "sector": "Automotive",
            "catalyst": "Production ramp-up at Gigafactory",
            "reasoning": "Tesla is increasing production capacity to meet growing demand for electric vehicles.",
            "sentiment": 0.65,
            "confidence": 0.70,
            "micro_confidence": 0.70,
            "final_confidence": 0.75,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC),
        },
        {
            "ticker": "AMZN",
            "company_name": "Amazon.com Inc.",
            "sector": "E-commerce",
            "catalyst": "AWS revenue beating estimates",
            "reasoning": "Amazon Web Services continues to show strong growth despite market headwinds.",
            "sentiment": 0.70,
            "confidence": 0.75,
            "micro_confidence": 0.75,
            "final_confidence": 0.78,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC),
        },
        {
            "ticker": "META",
            "company_name": "Meta Platforms Inc.",
            "sector": "Technology",
            "catalyst": "AI investments showing returns",
            "reasoning": "Meta's AI initiatives are starting to translate into revenue growth.",
            "sentiment": 0.60,
            "confidence": 0.65,
            "micro_confidence": 0.65,
            "final_confidence": 0.68,
            "price_impact": "neutral",
            "analysis_timestamp": datetime.now(UTC),
        },
    ],
    "metadata": {
        "articles_fetched": 20,
        "articles_processed": 20,
        "total_insights": 6,
        "high_confidence_insights": 3,
        "sectors_mapped": 4,
        "analysis_duration_seconds": 45,
    },
    "created_at": datetime.now(UTC),
}

# Insert the report
result = db.market_reports.insert_one(report)
print(f"✅ Created test report with ID: {result.inserted_id}")
print(f"📊 Report contains {len(report['top_stock_insights'])} stock insights")
print(f"🎯 Tier distribution:")
print(f"   - High Confidence (≥0.85): {sum(1 for s in report['top_stock_insights'] if s['final_confidence'] >= 0.85)}")
print(f"   - Emerging (0.70-0.85): {sum(1 for s in report['top_stock_insights'] if 0.70 <= s['final_confidence'] < 0.85)}")
print(f"   - Watchlist (<0.70): {sum(1 for s in report['top_stock_insights'] if s['final_confidence'] < 0.70)}")
print(f"\n✅ You can now test the tier UI features!")
