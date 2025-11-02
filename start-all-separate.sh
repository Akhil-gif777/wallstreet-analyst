#!/bin/bash

# =============================================================================
# Market Analyst - Startup Script (Separate Terminal Windows)
# Opens backend and frontend in separate terminal windows
# Works on macOS
# =============================================================================

echo "════════════════════════════════════════════════════════════════"
echo "  🚀 Market Analyst AI - Starting All Services"
echo "════════════════════════════════════════════════════════════════"
echo ""

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# =============================================================================
# Check Prerequisites
# =============================================================================

echo "📋 Checking prerequisites..."
echo ""

# Check MongoDB
if ! pgrep -x "mongod" > /dev/null; then
    echo -e "${YELLOW}⚠️  MongoDB not running - starting in new window...${NC}"
    osascript -e 'tell app "Terminal" to do script "mongod"'
    sleep 2
else
    echo -e "${GREEN}✅ MongoDB is running${NC}"
fi

# Check Ollama
if ! pgrep -x "ollama" > /dev/null && ! curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Ollama not running - starting in new window...${NC}"
    osascript -e 'tell app "Terminal" to do script "ollama serve"'
    sleep 2
else
    echo -e "${GREEN}✅ Ollama is running${NC}"
fi

echo ""

# =============================================================================
# Backend Setup
# =============================================================================

echo -e "${BLUE}🔧 Setting up Backend...${NC}"
cd "$PROJECT_DIR/back-end"

if [ ! -f ".env" ]; then
    echo "Creating backend .env..."
    cat > .env << 'EOF'
# MongoDB
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=market_analyst

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b

# Your API keys (already in project)
NEWS_API_KEY=574cbe4b2cbe4170bfd195df99d4f0f1
FMP_API_KEY=DxIMFIx5e9KT8iGayXCHMdYasiLtdrIQ
REDDIT_CLIENT_ID=GnPIf2IWiPPIwKwaiR7sPw
REDDIT_CLIENT_SECRET=GaMaUT5eZz_ZbBCrJA9dRX0x140pKA

# Authentication (generate new key in production!)
SECRET_KEY=dev-secret-key-change-in-production

# Analysis Settings (quick mode)
MAX_ARTICLES_PER_RUN=50
MIN_CONFIDENCE_THRESHOLD=0.7
EOF
    echo -e "${GREEN}✅ Created backend .env${NC}"
fi

echo "Installing backend dependencies..."
uv sync
echo -e "${GREEN}✅ Backend ready${NC}"
echo ""

cd "$PROJECT_DIR"

# =============================================================================
# Frontend Setup
# =============================================================================

echo -e "${BLUE}🔧 Setting up Frontend...${NC}"
cd "$PROJECT_DIR/front-end/Financial Dashboard UI Design"

if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
fi

if [ ! -f ".env" ]; then
    echo "Creating frontend .env..."
    cat > .env << 'EOF'
VITE_API_BASE_URL=http://localhost:8000
VITE_ENV=development
EOF
    echo -e "${GREEN}✅ Created frontend .env${NC}"
fi

echo ""

cd "$PROJECT_DIR"

# =============================================================================
# Start Services in Separate Terminal Windows
# =============================================================================

echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}  ✅ Opening Backend and Frontend in separate windows...${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Start Backend in new terminal
osascript <<EOF
tell application "Terminal"
    do script "cd \"$PROJECT_DIR/back-end\" && echo '🔥 Starting Backend Server...' && uv run uvicorn app.main:app --reload"
    activate
end tell
EOF

sleep 1

# Start Frontend in new terminal
osascript <<EOF
tell application "Terminal"
    do script "cd \"$PROJECT_DIR/front-end/Financial Dashboard UI Design\" && echo '🎨 Starting Frontend Server...' && npm run dev"
end tell
EOF

echo ""
echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}  🎉 Services Started!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📊 Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "🎨 Frontend: http://localhost:5173"
echo ""
echo "🧪 Quick Tests:"
echo "   curl -X POST http://localhost:8000/api/v1/auth/demo | jq"
echo "   curl -X POST http://localhost:8000/api/v1/analyze/run | jq"
echo ""
echo "💡 Tip: Open http://localhost:5173 in your browser"
echo ""
echo "🛑 To stop: Close the terminal windows or press Ctrl+C in each"
echo ""
echo "════════════════════════════════════════════════════════════════"

