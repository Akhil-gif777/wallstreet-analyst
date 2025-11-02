"""
Sync test report with stock_insights collection
"""
import pymongo
from datetime import datetime, UTC
from bson import ObjectId

# Connect to MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["market_analyst"]

# Get the test report
report = db.market_reports.find_one({"report_id": "run_20251101_205234"})

if not report:
    print("❌ Test report not found")
    exit(1)

print(f"✅ Found test report: {report['report_id']}")

# Clear old stock_insights
result = db.stock_insights.delete_many({})
print(f"🗑️  Deleted {result.deleted_count} old stock insights")

# Create stock_insights from report
run_id = report['report_id']
insights_to_insert = []

for insight in report['top_stock_insights']:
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
        "run_id": run_id,
        "created_at": datetime.now(UTC),
    }
    insights_to_insert.append(stock_insight)

if insights_to_insert:
    result = db.stock_insights.insert_many(insights_to_insert)
    print(f"✅ Inserted {len(result.inserted_ids)} stock insights")
    print(f"📊 Run ID: {run_id}")
    print(f"🎯 Stocks: {', '.join([s['ticker'] for s in insights_to_insert])}")
else:
    print("❌ No insights to insert")

print("\n✅ Data synced! Dashboard and Stocks view should now show the same data.")
