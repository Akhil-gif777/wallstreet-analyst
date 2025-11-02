#!/bin/bash

# Development startup script for Market Analyst Frontend
# This script ensures all dependencies are installed and starts the dev server

set -e

echo "🚀 Starting Market Analyst Frontend Development Server"
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
    echo "✅ Dependencies installed"
    echo ""
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file..."
    cat > .env << EOF
# Backend API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Environment
VITE_ENV=development
EOF
    echo "✅ .env file created"
    echo ""
fi

# Check if backend is running
echo "🔍 Checking if backend is running..."
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "✅ Backend is running"
else
    echo "⚠️  Warning: Backend is not running on http://localhost:8000"
    echo "   Please start the backend first:"
    echo "   cd ../../back-end && uv run uvicorn app.main:app --reload"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo ""
echo "🎨 Starting Vite dev server..."
echo "Frontend will be available at: http://localhost:5173"
echo ""

npm run dev

