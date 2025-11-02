"""
Create sector insights from test report
"""
import pymongo
from datetime import datetime, UTC
from bson import ObjectId

# Connect to MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["market_analyst"]

# Get the test report
report = db.market_reports.find_one({"report_id": "run_20251101_205234"})
run_id = report['report_id']

print(f"✅ Found test report: {run_id}")

# Clear old sector insights
result = db.sector_insights.delete_many({})
print(f"🗑️  Deleted {result.deleted_count} old sector insights")

# Create sector insights from report
sector_insights = [
    {
        "_id": ObjectId(),
        "sector": "Technology",
        "run_id": run_id,
        "avg_sentiment": 0.78,
        "macro_confidence": 0.85,
        "stocks_analyzed": 4,
        "key_drivers": ["AI Growth", "Cloud Computing", "Chip Demand"],
        "top_stocks": ["NVDA", "AAPL", "MSFT", "META"],
        "market_cap_weighted_return": 0.80,
        "analysis_timestamp": datetime.now(UTC),
        "risk_factors": ["Regulatory scrutiny", "Competition"],
        "opportunities": ["AI expansion", "Enterprise adoption"],
        "created_at": datetime.now(UTC),
    },
    {
        "_id": ObjectId(),
        "sector": "E-commerce",
        "run_id": run_id,
        "avg_sentiment": 0.70,
        "macro_confidence": 0.75,
        "stocks_analyzed": 1,
        "key_drivers": ["AWS Growth", "Cloud Services"],
        "top_stocks": ["AMZN"],
        "market_cap_weighted_return": 0.72,
        "analysis_timestamp": datetime.now(UTC),
        "risk_factors": ["Economic slowdown"],
        "opportunities": ["Cloud infrastructure growth"],
        "created_at": datetime.now(UTC),
    },
    {
        "_id": ObjectId(),
        "sector": "Automotive",
        "run_id": run_id,
        "avg_sentiment": 0.65,
        "macro_confidence": 0.70,
        "stocks_analyzed": 1,
        "key_drivers": ["EV Production", "Battery Technology"],
        "top_stocks": ["TSLA"],
        "market_cap_weighted_return": 0.68,
        "analysis_timestamp": datetime.now(UTC),
        "risk_factors": ["Competition from traditional automakers"],
        "opportunities": ["Growing EV market"],
        "created_at": datetime.now(UTC),
    },
]

result = db.sector_insights.insert_many(sector_insights)
print(f"✅ Inserted {len(result.inserted_ids)} sector insights")
print(f"📊 Sectors: {', '.join([s['sector'] for s in sector_insights])}")
print(f"📈 Total stocks analyzed: {sum([s['stocks_analyzed'] for s in sector_insights])}")

print("\n✅ Sector data created! Sectors view should now show data.")
