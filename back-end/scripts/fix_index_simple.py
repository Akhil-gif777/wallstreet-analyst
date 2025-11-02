"""
Simple script to fix the MongoDB index issue
Run with: python3 scripts/fix_index_simple.py
"""

import pymongo

# Connect to MongoDB
client = pymongo.MongoClient("mongodb://localhost:27017")
db = client["market_analyst"]
collection = db["market_reports"]

print("\n=== Fixing Reports Index ===\n")

# Show current indexes
print("Current indexes:")
for idx in collection.list_indexes():
    print(f"  - {idx['name']}: {idx.get('key', {})}")

# Drop the bad index
print("\nDropping 'date_1' index...")
try:
    collection.drop_index("date_1")
    print("✅ Successfully dropped 'date_1' index")
except Exception as e:
    print(f"⚠️  {e}")

# Create proper index
print("\nCreating 'report_date' index...")
try:
    collection.create_index([("report_date", 1)])
    print("✅ Successfully created 'report_date' index")
except Exception as e:
    print(f"⚠️  {e}")

# Show final indexes
print("\nFinal indexes:")
for idx in collection.list_indexes():
    print(f"  - {idx['name']}: {idx.get('key', {})}")

print("\n✅ Done! Run a new analysis now.\n")
