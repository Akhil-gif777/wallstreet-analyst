#!/bin/bash
# Fix the MongoDB index issue preventing reports from being saved

echo ""
echo "=== Fixing Market Reports Index ==="
echo ""

# Connect to MongoDB and drop the bad index
mongosh market_analyst --eval "
  print('Current indexes:');
  db.market_reports.getIndexes().forEach(idx => print('  - ' + idx.name + ': ' + JSON.stringify(idx.key)));

  print('');
  print('Dropping date_1 index...');
  try {
    db.market_reports.dropIndex('date_1');
    print('✅ Successfully dropped date_1 index');
  } catch (e) {
    print('⚠️  Index might not exist: ' + e);
  }

  print('');
  print('Creating index on report_date...');
  try {
    db.market_reports.createIndex({ report_date: 1 }, { name: 'report_date_1' });
    print('✅ Successfully created report_date_1 index');
  } catch (e) {
    print('⚠️  Could not create index: ' + e);
  }

  print('');
  print('Final indexes:');
  db.market_reports.getIndexes().forEach(idx => print('  - ' + idx.name + ': ' + JSON.stringify(idx.key)));

  print('');
  print('✅ Index fix complete! You can now run a new analysis.');
  print('');
"
