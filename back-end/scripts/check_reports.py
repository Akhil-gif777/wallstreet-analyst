#!/usr/bin/env python3
"""
Quick script to check reports in MongoDB
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient


async def check_reports():
    """Check what reports exist in MongoDB"""
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["market_analyst"]
    reports_collection = db["market_reports"]

    # Count total reports
    total_count = await reports_collection.count_documents({})
    print(f"\n=== MongoDB Reports Check ===")
    print(f"Total reports in database: {total_count}\n")

    if total_count == 0:
        print("❌ No reports found in database!")
        print("   This means reports are not being saved.")
        print("   Check backend logs for errors during report generation.")
        await client.close()
        return

    # Get all reports sorted by date
    print("Recent reports:")
    cursor = reports_collection.find({}).sort("report_date", -1).limit(10)

    async for idx, report in enumerate(cursor, 1):
        report_id = report.get('report_id', 'Unknown')
        report_date = report.get('report_date')
        insights_count = len(report.get('top_stock_insights', []))

        print(f"\n{idx}. Report ID: {report_id}")
        print(f"   Date: {report_date}")
        print(f"   Top Stock Insights: {insights_count}")
        print(f"   MongoDB _id: {report.get('_id')}")

        # Show first 3 stock tickers if available
        top_stocks = report.get('top_stock_insights', [])[:3]
        if top_stocks:
            tickers = [s.get('ticker', 'N/A') for s in top_stocks]
            print(f"   Top 3 stocks: {', '.join(tickers)}")

    await client.close()
    print("\n" + "="*30 + "\n")


if __name__ == "__main__":
    asyncio.run(check_reports())
