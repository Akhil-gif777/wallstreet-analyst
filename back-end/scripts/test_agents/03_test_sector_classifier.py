"""
Test Agent 3: Sector Classifier
Shows how tickers are validated and classified into GICS sectors
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb, get_collection
from app.agents.sector_classifier import SectorClassifierAgent

async def test():
    print("\n" + "="*80)
    print("🧪 AGENT 3: SECTOR CLASSIFIER")
    print("="*80 + "\n")
    
    print("📋 What this agent does:")
    print("   • Takes extracted entities")
    print("   • Validates each ticker against GICS taxonomy")
    print("   • Assigns primary sector (e.g., Information Technology)")
    print("   • Assigns industry group (e.g., Semiconductors)")
    print("   • Handles multi-sector companies (e.g., Amazon = Tech + Retail)\n")
    
    await connect_to_mongodb()
    
    # Get entities
    entities_collection = get_collection("entities")
    cursor = entities_collection.find().limit(20)
    entities = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        entities.append(doc)
    
    print(f"🏷️  Testing with {len(entities)} entities from MongoDB\n")
    
    if not entities:
        print("❌ No entities found. Run Agents 1 & 2 first!\n")
        await disconnect_from_mongodb()
        return
    
    agent = SectorClassifierAgent()
    state = {"entities": entities, "metadata": {}, "errors": []}
    
    print("🔄 Running Sector Classifier...\n")
    result = await agent.execute(state)
    
    classifications = result.get("sector_classifications", [])
    
    print("="*80)
    print("📊 RESULTS")
    print("="*80 + "\n")
    
    print(f"✅ Tickers classified: {len(classifications)}\n")
    
    # By sector
    by_sector = {}
    for c in classifications:
        sector = c.get("primary_sector", "Unknown")
        if sector not in by_sector:
            by_sector[sector] = []
        by_sector[sector].append(c.get("ticker"))
    
    print("🏢 By Sector:")
    for sector, tickers in sorted(by_sector.items()):
        print(f"\n   {sector}:")
        print(f"   └─ {', '.join(tickers[:5])}")
        if len(tickers) > 5:
            print(f"      ... and {len(tickers)-5} more")
    
    print(f"\n📄 Sample Classifications (first 5):\n")
    for i, c in enumerate(classifications[:5], 1):
        print(f"{i}. {c.get('ticker')} → {c.get('primary_sector')}")
        print(f"   Industry: {c.get('industry_group')}")
        print(f"   Method: {c.get('classification_method')}")
        print(f"   Confidence: {c.get('confidence', 0):.2f}")
        print()
    
    print("="*80)
    print("✅ Agent 3 Complete!")
    print(f"   Input: {len(entities)} entities")
    print(f"   Output: {len(classifications)} validated tickers in {len(by_sector)} sectors")
    print("="*80 + "\n")
    
    await disconnect_from_mongodb()

if __name__ == "__main__":
    asyncio.run(test())

