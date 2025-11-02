#!/bin/bash

# Quick script to restart the frontend with new config

echo "🔄 Restarting frontend on port 5173..."

# Kill any existing Vite processes
pkill -f vite || true

# Navigate to frontend
cd "front-end/Financial Dashboard UI Design"

# Start fresh
echo "🚀 Starting frontend on http://localhost:5173..."
npm run dev

