#!/bin/bash

# =============================================================================
# Stop All Services
# =============================================================================

echo "🛑 Stopping Market Analyst AI Services..."
echo ""

# Try to kill by PID files
if [ -f ".backend.pid" ]; then
    BACKEND_PID=$(cat .backend.pid)
    kill $BACKEND_PID 2>/dev/null && echo "✅ Stopped backend (PID: $BACKEND_PID)"
    rm .backend.pid
fi

if [ -f ".frontend.pid" ]; then
    FRONTEND_PID=$(cat .frontend.pid)
    kill $FRONTEND_PID 2>/dev/null && echo "✅ Stopped frontend (PID: $FRONTEND_PID)"
    rm .frontend.pid
fi

# Also kill by process name (in case PID files don't exist)
pkill -f "uvicorn app.main:app" && echo "✅ Stopped uvicorn processes"
pkill -f "vite" && echo "✅ Stopped vite processes"

echo ""
echo "✅ All services stopped!"

