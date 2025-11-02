#!/usr/bin/env python3
"""
Fix the MongoDB index issue preventing reports from being saved
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient


async def fix_index():
    """Drop the incorrect 'date' index and verify reports collection"""
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["market_analyst"]
    reports_collection = db["market_reports"]

    print("\n=== Fixing Market Reports Index ===\n")

    # List current indexes
    print("Current indexes:")
    indexes = await reports_collection.list_indexes().to_list(None)
    for idx in indexes:
        print(f"  - {idx['name']}: {idx.get('key', {})}")

    # Drop the problematic 'date_1' index
    print("\nDropping 'date_1' index...")
    try:
        await reports_collection.drop_index("date_1")
        print("✅ Successfully dropped 'date_1' index")
    except Exception as e:
        print(f"⚠️  Could not drop index (might not exist): {e}")

    # Create proper index on report_date
    print("\nCreating index on 'report_date'...")
    try:
        await reports_collection.create_index("report_date", name="report_date_1")
        print("✅ Successfully created 'report_date_1' index")
    except Exception as e:
        print(f"⚠️  Could not create index: {e}")

    # Verify indexes
    print("\nFinal indexes:")
    indexes = await reports_collection.list_indexes().to_list(None)
    for idx in indexes:
        print(f"  - {idx['name']}: {idx.get('key', {})}")

    await client.close()
    print("\n✅ Index fix complete! You can now run a new analysis.\n")


if __name__ == "__main__":
    asyncio.run(fix_index())
