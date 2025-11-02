#!/bin/bash

# Quick connection test script

echo "🧪 Testing Backend & Frontend Connection"
echo "═══════════════════════════════════════════════════════"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Test Backend
echo "1️⃣  Testing Backend (http://localhost:8000)..."
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend is responding${NC}"
    curl -s http://localhost:8000/api/v1/health | jq
else
    echo -e "${RED}❌ Backend is NOT responding${NC}"
    echo "   Start it with: cd back-end && uv run uvicorn app.main:app --reload"
fi

echo ""

# Test Frontend
echo "2️⃣  Testing Frontend (http://localhost:5173)..."
if curl -s http://localhost:5173 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is responding${NC}"
    echo "   Open in browser: http://localhost:5173"
else
    echo -e "${RED}❌ Frontend is NOT responding${NC}"
    echo "   Start it with: cd front-end/Financial\ Dashboard\ UI\ Design/ && npm run dev"
fi

echo ""

# Test MongoDB
echo "3️⃣  Testing MongoDB (port 27017)..."
if pgrep -x "mongod" > /dev/null; then
    echo -e "${GREEN}✅ MongoDB is running${NC}"
else
    echo -e "${RED}❌ MongoDB is NOT running${NC}"
    echo "   Start it with: mongod"
fi

echo ""

# Test Ollama
echo "4️⃣  Testing Ollama (http://localhost:11434)..."
if curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Ollama is responding${NC}"
else
    echo -e "${RED}❌ Ollama is NOT responding${NC}"
    echo "   Start it with: ollama serve"
fi

echo ""
echo "═══════════════════════════════════════════════════════"
echo ""

# Test Analysis API
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "🧪 Testing Analysis API..."
    echo ""
    echo "Triggering quick analysis:"
    curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=quick" 2>/dev/null | jq
    echo ""
    echo "Checking status:"
    curl -s http://localhost:8000/api/v1/analyze/status | jq
fi

echo ""
echo "═══════════════════════════════════════════════════════"
echo "✅ Test complete!"
echo ""
echo "Next steps:"
echo "1. Make sure all 4 services are running (✅ above)"
echo "2. Open http://localhost:5173 in browser"
echo "3. Open browser console (F12)"
echo "4. Click 'Run New Analysis'"
echo "5. Watch console logs and backend terminal"
echo ""

