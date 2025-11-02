"""
Create a second test run to demonstrate run number incrementing
"""
import pymongo
from datetime import datetime, UTC, timedelta
from bson import ObjectId

# Connect to MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["market_analyst"]

# Create second report with different run_id
run_id_2 = f"run_{(datetime.now(UTC) + timedelta(minutes=5)).strftime('%Y%m%d_%H%M%S')}"

report_2 = {
    "_id": ObjectId(),
    "report_id": run_id_2,
    "report_date": datetime.now(UTC) + timedelta(minutes=5),
    "run_id": run_id_2,
    "market_narrative": {
        "market_regime": "rotation",
        "market_breadth": 0.58,
        "dominant_themes": ["Earnings Season", "Fed Policy", "Sector Rotation"],
        "sector_rankings": [
            {"sector": "Healthcare", "sentiment": 0.68, "aggregate_score": 0.68, "stock_count": 2, "rank": 1},
            {"sector": "Finance", "sentiment": 0.62, "aggregate_score": 0.62, "stock_count": 2, "rank": 2},
        ],
    },
    "top_stock_insights": [
        {
            "ticker": "UNH",
            "company_name": "UnitedHealth Group",
            "sector": "Healthcare",
            "catalyst": "Strong Medicare Advantage enrollment growth",
            "reasoning": "UnitedHealth continues to dominate the Medicare Advantage market with exceptional member growth.",
            "sentiment": 0.82,
            "confidence": 0.78,
            "micro_confidence": 0.78,
            "final_confidence": 0.88,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        },
        {
            "ticker": "JNJ",
            "company_name": "Johnson & Johnson",
            "sector": "Healthcare",
            "catalyst": "Pharmaceutical division outperforming expectations",
            "reasoning": "J&J's pharma portfolio is driving strong revenue growth despite headwinds in consumer health.",
            "sentiment": 0.72,
            "confidence": 0.75,
            "micro_confidence": 0.75,
            "final_confidence": 0.80,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        },
        {
            "ticker": "JPM",
            "company_name": "JPMorgan Chase",
            "sector": "Finance",
            "catalyst": "Net interest income benefiting from rate environment",
            "reasoning": "JPMorgan is capitalizing on higher rates with strong net interest income growth.",
            "sentiment": 0.68,
            "confidence": 0.70,
            "micro_confidence": 0.70,
            "final_confidence": 0.76,
            "price_impact": "positive",
            "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        },
        {
            "ticker": "BAC",
            "company_name": "Bank of America",
            "sector": "Finance",
            "catalyst": "Deposit growth stabilizing",
            "reasoning": "Bank of America seeing stabilization in deposits after recent volatility.",
            "sentiment": 0.62,
            "confidence": 0.65,
            "micro_confidence": 0.65,
            "final_confidence": 0.72,
            "price_impact": "neutral",
            "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        },
        {
            "ticker": "DIS",
            "company_name": "Walt Disney Company",
            "sector": "Entertainment",
            "catalyst": "Streaming profitability improving",
            "reasoning": "Disney+ is approaching profitability with subscriber growth and cost controls.",
            "sentiment": 0.58,
            "confidence": 0.62,
            "micro_confidence": 0.62,
            "final_confidence": 0.68,
            "price_impact": "neutral",
            "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        },
    ],
    "metadata": {
        "articles_fetched": 18,
        "articles_processed": 18,
        "total_insights": 5,
        "high_confidence_insights": 2,
        "sectors_mapped": 3,
        "analysis_duration_seconds": 52,
    },
    "created_at": datetime.now(UTC) + timedelta(minutes=5),
}

# Insert the second report
result = db.market_reports.insert_one(report_2)
print(f"✅ Created second report with ID: {result.inserted_id}")
print(f"📊 Report ID: {run_id_2}")

# Create stock_insights for run 2
insights_to_insert = []
for insight in report_2['top_stock_insights']:
    stock_insight = {
        "_id": ObjectId(),
        "ticker": insight["ticker"],
        "company_name": insight["company_name"],
        "sector": insight["sector"],
        "catalyst": insight["catalyst"],
        "reasoning": insight["reasoning"],
        "sentiment": insight["sentiment"],
        "confidence": insight["confidence"],
        "micro_confidence": insight["micro_confidence"],
        "final_confidence": insight["final_confidence"],
        "price_impact": insight["price_impact"],
        "analysis_timestamp": insight["analysis_timestamp"],
        "run_id": run_id_2,
        "created_at": datetime.now(UTC) + timedelta(minutes=5),
    }
    insights_to_insert.append(stock_insight)

result = db.stock_insights.insert_many(insights_to_insert)
print(f"✅ Inserted {len(result.inserted_ids)} stock insights for Run #2")

# Create sector insights for run 2
sector_insights = [
    {
        "_id": ObjectId(),
        "sector": "Healthcare",
        "run_id": run_id_2,
        "avg_sentiment": 0.77,
        "macro_confidence": 0.84,
        "stocks_analyzed": 2,
        "key_drivers": ["Medicare Growth", "Pharma Performance"],
        "top_stocks": ["UNH", "JNJ"],
        "market_cap_weighted_return": 0.79,
        "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        "risk_factors": ["Regulatory changes"],
        "opportunities": ["Aging population growth"],
        "created_at": datetime.now(UTC) + timedelta(minutes=5),
    },
    {
        "_id": ObjectId(),
        "sector": "Finance",
        "run_id": run_id_2,
        "avg_sentiment": 0.65,
        "macro_confidence": 0.73,
        "stocks_analyzed": 2,
        "key_drivers": ["Net Interest Income", "Rate Environment"],
        "top_stocks": ["JPM", "BAC"],
        "market_cap_weighted_return": 0.67,
        "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        "risk_factors": ["Economic slowdown"],
        "opportunities": ["Higher rates benefiting margins"],
        "created_at": datetime.now(UTC) + timedelta(minutes=5),
    },
    {
        "_id": ObjectId(),
        "sector": "Entertainment",
        "run_id": run_id_2,
        "avg_sentiment": 0.58,
        "macro_confidence": 0.68,
        "stocks_analyzed": 1,
        "key_drivers": ["Streaming Profitability"],
        "top_stocks": ["DIS"],
        "market_cap_weighted_return": 0.60,
        "analysis_timestamp": datetime.now(UTC) + timedelta(minutes=5),
        "risk_factors": ["Content costs", "Subscriber churn"],
        "opportunities": ["Direct-to-consumer growth"],
        "created_at": datetime.now(UTC) + timedelta(minutes=5),
    },
]

result = db.sector_insights.insert_many(sector_insights)
print(f"✅ Inserted {len(result.inserted_ids)} sector insights for Run #2")

# Verify distinct run_ids
run_ids = db.stock_insights.distinct("run_id")
print(f"\n📈 Total distinct runs: {len(run_ids)}")
print(f"🎯 Run IDs: {', '.join(run_ids)}")

print(f"\n🎯 Tier distribution for Run #2:")
print(f"   - High Confidence (≥0.85): {sum(1 for s in report_2['top_stock_insights'] if s['final_confidence'] >= 0.85)}")
print(f"   - Emerging (0.70-0.85): {sum(1 for s in report_2['top_stock_insights'] if 0.70 <= s['final_confidence'] < 0.85)}")
print(f"   - Watchlist (<0.70): {sum(1 for s in report_2['top_stock_insights'] if s['final_confidence'] < 0.70)}")

print("\n✅ Run #2 created! The UI should now show Run #2 as the latest.")
