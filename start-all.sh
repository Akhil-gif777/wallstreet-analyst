#!/bin/bash

# =============================================================================
# Market Analyst - Complete Startup Script
# Starts both backend and frontend servers
# =============================================================================

set -e

echo "════════════════════════════════════════════════════════════════"
echo "  🚀 Market Analyst AI - Starting All Services"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# =============================================================================
# Check Prerequisites
# =============================================================================

echo "📋 Checking prerequisites..."
echo ""

# Check if MongoDB is running
if ! pgrep -x "mongod" > /dev/null; then
    echo -e "${YELLOW}⚠️  MongoDB is not running${NC}"
    echo "   Please start MongoDB first:"
    echo "   Terminal: mongod"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✅ MongoDB is running${NC}"
fi

# Check if Ollama is running
if ! pgrep -x "ollama" > /dev/null && ! curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Ollama is not running${NC}"
    echo "   Please start Ollama first:"
    echo "   Terminal: ollama serve"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✅ Ollama is running${NC}"
fi

echo ""

# =============================================================================
# Backend Setup
# =============================================================================

echo -e "${BLUE}🔧 Setting up Backend...${NC}"
echo ""

cd back-end

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  Backend .env file not found${NC}"
    echo "   Creating from .env.example..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✅ Created .env file${NC}"
    else
        echo -e "${RED}❌ .env.example not found - you may need to configure manually${NC}"
    fi
    echo ""
fi

# Install/sync backend dependencies
echo "📦 Syncing backend dependencies..."
uv sync
echo -e "${GREEN}✅ Backend dependencies ready${NC}"
echo ""

cd ..

# =============================================================================
# Frontend Setup
# =============================================================================

echo -e "${BLUE}🔧 Setting up Frontend...${NC}"
echo ""

cd "front-end/Financial Dashboard UI Design"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
else
    echo -e "${GREEN}✅ Frontend dependencies already installed${NC}"
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating frontend .env file..."
    cat > .env << EOF
# Backend API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Environment
VITE_ENV=development
EOF
    echo -e "${GREEN}✅ Created frontend .env file${NC}"
fi

echo ""

cd ../..

# =============================================================================
# Start Services
# =============================================================================

echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}  🎉 Setup Complete! Starting Services...${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo -e "${BLUE}Starting Backend Server...${NC}"
echo "   URL: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo ""

echo -e "${BLUE}Starting Frontend Server...${NC}"
echo "   URL: http://localhost:5173"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "  Press Ctrl+C to stop all services"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping all services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ All services stopped"
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start backend in background
cd back-end
uv run uvicorn app.main:app --reload > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 3

# Check if backend is running
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend started successfully${NC}"
else
    echo -e "${YELLOW}⚠️  Backend health check failed (may still be starting...)${NC}"
fi

echo ""

# Start frontend in background
cd "front-end/Financial Dashboard UI Design"
npm run dev > ../../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ../..

# Wait for frontend to start
echo "⏳ Waiting for frontend to start..."
sleep 3

echo ""
echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}  ✅ All Services Running!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📊 Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "🎨 Frontend: http://localhost:5173"
echo ""
echo "📝 Logs:"
echo "   Backend:  tail -f backend.log"
echo "   Frontend: tail -f frontend.log"
echo ""
echo "🧪 Quick Test:"
echo "   Demo Login: curl -X POST http://localhost:8000/api/v1/auth/demo | jq"
echo "   Run Analysis: curl -X POST http://localhost:8000/api/v1/analyze/run | jq"
echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  Press Ctrl+C to stop all services"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Keep script running and show live logs
echo "📊 Live Backend Logs (Ctrl+C to stop):"
echo "────────────────────────────────────────────────────────────────"
tail -f backend.log

