#!/bin/bash

# =============================================================================
# Simple Startup Script - No Fancy Checks, Just Start
# =============================================================================

echo "🚀 Starting Market Analyst AI"
echo ""

# Get project directory
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# =============================================================================
# Start Backend
# =============================================================================

echo "🔥 Starting Backend on http://localhost:8000..."
cd "$PROJECT_DIR/back-end"

# Start in background
uv run uvicorn app.main:app --reload > "$PROJECT_DIR/backend.log" 2>&1 &
BACKEND_PID=$!

echo "   PID: $BACKEND_PID"
echo "   Logs: tail -f backend.log"
echo ""

# Wait a bit
sleep 2

# =============================================================================
# Start Frontend
# =============================================================================

echo "🎨 Starting Frontend on http://localhost:5173..."
cd "$PROJECT_DIR/front-end/Financial Dashboard UI Design"

# Start in background
npm run dev > "$PROJECT_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!

echo "   PID: $FRONTEND_PID"
echo "   Logs: tail -f frontend.log"
echo ""

# Wait a bit
sleep 2

# =============================================================================
# Done
# =============================================================================

echo "════════════════════════════════════════════════════════════"
echo "✅ Services Started!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📊 Backend:  http://localhost:8000"
echo "   Docs:     http://localhost:8000/docs"
echo ""
echo "🎨 Frontend: http://localhost:5173"
echo ""
echo "📝 View Logs:"
echo "   Backend:  tail -f backend.log"
echo "   Frontend: tail -f frontend.log"
echo ""
echo "🛑 Stop Services:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo "   or: pkill -f uvicorn && pkill -f vite"
echo ""
echo "🧪 Quick Test (wait 10 seconds, then run):"
echo "   curl http://localhost:8000/api/v1/health | jq"
echo "   curl -X POST http://localhost:8000/api/v1/analyze/run | jq"
echo ""
echo "💡 Open http://localhost:5173 in your browser!"
echo ""

# Save PIDs for reference
echo "$BACKEND_PID" > .backend.pid
echo "$FRONTEND_PID" > .frontend.pid

echo "Process IDs saved to .backend.pid and .frontend.pid"
echo ""

