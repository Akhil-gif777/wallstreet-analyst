# 🚀 Developer Quick Start Guide

## ⚡ Fastest Way to Run Everything

---

## 🎯 **One-Command Startup**

### **Option 1: Separate Terminal Windows (Recommended)**

```bash
./start-all-separate.sh
```

This will:
1. ✅ Check MongoDB and Ollama are running
2. ✅ Install dependencies if needed
3. ✅ Create .env files if missing
4. ✅ Open backend in new Terminal window
5. ✅ Open frontend in new Terminal window
6. ✅ Both services running separately

**Perfect for:** macOS development, keeping logs separate

---

### **Option 2: Single Window (Background)**

```bash
./start-all.sh
```

This will:
1. ✅ Same setup as Option 1
2. ✅ Runs both services in background
3. ✅ Shows live backend logs
4. ✅ Press Ctrl+C to stop all

**Perfect for:** Quick testing, automated scripts

---

## 🛠️ **Manual Startup** (If Scripts Don't Work)

### **4 Terminal Windows:**

```bash
# Terminal 1: MongoDB
mongod

# Terminal 2: Ollama
ollama serve

# Terminal 3: Backend
cd back-end
uv run uvicorn app.main:app --reload

# Terminal 4: Frontend
cd front-end/Financial\ Dashboard\ UI\ Design/
npm run dev
```

---

## 🧪 **Verify Everything Works**

### **1. Check Services**

```bash
# Backend health
curl http://localhost:8000/api/v1/health

# Should return:
# {
#   "status": "healthy",
#   "mongodb": "up",
#   "ollama": "up"
# }
```

### **2. Test Auth**

```bash
# Demo login
curl -X POST http://localhost:8000/api/v1/auth/demo | jq

# Should return JWT token and user data
```

### **3. Test Quick Analysis**

```bash
# Run quick analysis (1-2 min)
curl -X POST http://localhost:8000/api/v1/analyze/run | jq

# Check status
curl http://localhost:8000/api/v1/analyze/status | jq

# After 1-2 minutes, get report
curl http://localhost:8000/api/v1/reports/latest | jq
```

### **4. Open Frontend**

```bash
open http://localhost:5173
```

**Try:**
- Click "Try Demo Account"
- Should redirect to dashboard
- Click "Run New Analysis" button
- Should complete in 1-2 minutes (quick mode)

---

## 📊 **Service URLs**

| Service | URL | Purpose |
|---------|-----|---------|
| **Backend API** | http://localhost:8000 | REST API |
| **API Docs** | http://localhost:8000/docs | Interactive Swagger docs |
| **Frontend** | http://localhost:5173 | React UI |
| **MongoDB** | mongodb://localhost:27017 | Database |
| **Ollama** | http://localhost:11434 | AI/LLM |

---

## 🐛 **Troubleshooting**

### **Issue: "MongoDB not running"**

```bash
# Start MongoDB
mongod

# Or if using Homebrew
brew services start mongodb-community
```

### **Issue: "Ollama not running"**

```bash
# Start Ollama
ollama serve

# Verify it's running
curl http://localhost:11434
```

### **Issue: "Port already in use"**

```bash
# Find what's using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use different port
cd back-end
uv run uvicorn app.main:app --reload --port 8001
```

### **Issue: "Dependencies not installed"**

```bash
# Backend
cd back-end
uv sync

# Frontend
cd front-end/Financial\ Dashboard\ UI\ Design/
npm install
```

---

## 🎯 **Analysis Modes**

### **Quick Mode (Default - 1-2 min)**
```bash
curl -X POST http://localhost:8000/api/v1/analyze/run
```

### **Standard Mode (5-10 min)**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=standard"
```

### **Deep Mode (15-30 min)**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze/run?mode=deep"
```

---

## 📝 **Useful Commands**

### **Backend**
```bash
# Start backend
cd back-end && uv run uvicorn app.main:app --reload

# Run tests
cd back-end && uv run pytest

# Check health
curl http://localhost:8000/api/v1/health

# View logs (if using start-all.sh)
tail -f backend.log
```

### **Frontend**
```bash
# Start frontend
cd front-end/Financial\ Dashboard\ UI\ Design/ && npm run dev

# Build for production
npm run build

# View logs (if using start-all.sh)
tail -f frontend.log
```

### **Analysis**
```bash
# Run quick analysis
curl -X POST http://localhost:8000/api/v1/analyze/run

# Check status
curl http://localhost:8000/api/v1/analyze/status

# Get latest report
curl http://localhost:8000/api/v1/reports/latest | jq
```

---

## 🎉 **Quick Start Summary**

**Easiest way:**
```bash
./start-all-separate.sh
```

**Then:**
1. Open http://localhost:5173
2. Click "Try Demo Account"
3. Click "Run New Analysis"
4. Wait 1-2 minutes
5. See results!

**That's it!** 🚀

---

## 📚 **Documentation**

- `MASTER_INTEGRATION_COMPLETE.md` - Complete system overview
- `QUICK_ANALYSIS_MODE.md` - Analysis modes explained
- `AUTH_AND_SETTINGS_COMPLETE.md` - Authentication guide
- `READY_TO_LAUNCH.md` - Launch checklist

---

**Happy developing! 🎊**

