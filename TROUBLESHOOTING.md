# 🔧 Troubleshooting Guide

## Common Issues & Solutions

---

## 🌐 **Frontend "Connection Refused" on Port 5173**

### **Issue:**
```
This site can't be reached
localhost refused to connect
```

### **Solution:**
The Vite config was set to port 3000. I've updated it to port 5173 (standard Vite port).

**Try accessing:**
- ✅ http://localhost:5173 (now correct)
- ⚠️ http://localhost:3000 (old - don't use)

**If still not working:**

1. **Check if frontend is running:**
   ```bash
   lsof -i :5173
   # Should show node process
   ```

2. **Restart the frontend:**
   ```bash
   cd front-end/Financial\ Dashboard\ UI\ Design/
   npm run dev
   ```

3. **Check for errors in terminal:**
   Look for TypeScript errors or build failures

4. **Check if port is already in use:**
   ```bash
   lsof -i :5173
   kill -9 <PID>  # If something else is using it
   ```

---

## 🐛 **Backend Errors**

### **Issue: "ModuleNotFoundError: No module named 'email_validator'"**

**Solution:**
```bash
cd back-end
uv add email-validator
# or
uv sync
```

**Fixed in:** `pyproject.toml` (already added)

---

### **Issue: "error: Failed to spawn: `uvicorn`"**

**Solution:**
```bash
cd back-end
uv sync  # Reinstall all dependencies
```

---

### **Issue: "No module named 'bcrypt' or 'jwt'"**

**Solution:**
```bash
cd back-end
uv sync  # Install auth dependencies
```

**Fixed in:** `pyproject.toml` (already added bcrypt, pyjwt)

---

## 📦 **Dependency Issues**

### **Backend Dependencies Not Installing**

```bash
cd back-end

# Clean and reinstall
rm -rf .venv
uv sync

# If still fails, try:
uv sync --reinstall
```

### **Frontend Dependencies Not Installing**

```bash
cd front-end/Financial\ Dashboard\ UI\ Design/

# Clean and reinstall
rm -rf node_modules package-lock.json
npm install

# If fails, try:
npm install --legacy-peer-deps
```

---

## 🔌 **Connection Issues**

### **Frontend Can't Connect to Backend**

**Check backend is running:**
```bash
curl http://localhost:8000/api/v1/health
```

**If 404 or connection refused:**
1. Backend not running - start it:
   ```bash
   cd back-end
   uv run uvicorn app.main:app --reload
   ```

2. Wrong port - check backend logs for actual port

3. CORS issue - already configured, but verify in browser console

---

### **CORS Errors in Browser Console**

**Error:**
```
Access to XMLHttpRequest blocked by CORS policy
```

**Solution:**
Already configured in `back-end/app/main.py` (lines 68-74), but verify:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Should allow all in dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 🗄️ **Database Issues**

### **MongoDB Not Running**

**Check status:**
```bash
pgrep mongod
# or
brew services list | grep mongodb
```

**Start MongoDB:**
```bash
# Option 1: Direct
mongod

# Option 2: Homebrew
brew services start mongodb-community

# Option 3: Custom data directory
mongod --dbpath /path/to/data
```

---

### **MongoDB Connection Refused**

**Check connection string in `.env`:**
```bash
MONGODB_URI=mongodb://localhost:27017
```

**Test connection:**
```bash
mongosh
# Should connect and show MongoDB shell
```

---

## 🤖 **Ollama Issues**

### **Ollama Not Running**

**Check status:**
```bash
curl http://localhost:11434
# Should return: "Ollama is running"
```

**Start Ollama:**
```bash
ollama serve
```

**Download model if missing:**
```bash
ollama pull llama3.1:8b
```

---

## 🔑 **Environment Variables**

### **Backend .env Missing**

Create `back-end/.env`:
```bash
cd back-end
cat > .env << 'EOF'
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=market_analyst
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b
NEWS_API_KEY=574cbe4b2cbe4170bfd195df99d4f0f1
FMP_API_KEY=DxIMFIx5e9KT8iGayXCHMdYasiLtdrIQ
REDDIT_CLIENT_ID=GnPIf2IWiPPIwKwaiR7sPw
REDDIT_CLIENT_SECRET=GaMaUT5eZz_ZbBCrJA9dRX0x140pKA
SECRET_KEY=dev-secret-key-change-in-production
MAX_ARTICLES_PER_RUN=50
MIN_CONFIDENCE_THRESHOLD=0.7
EOF
```

### **Frontend .env Missing**

Create `front-end/Financial Dashboard UI Design/.env`:
```bash
cd front-end/Financial\ Dashboard\ UI\ Design/
cat > .env << 'EOF'
VITE_API_BASE_URL=http://localhost:8000
VITE_ENV=development
EOF
```

---

## 🚀 **Port Conflicts**

### **Backend Port 8000 Already in Use**

```bash
# Find what's using port 8000
lsof -i :8000

# Kill it
kill -9 <PID>

# Or use different port
uv run uvicorn app.main:app --reload --port 8001
# Update frontend .env: VITE_API_BASE_URL=http://localhost:8001
```

### **Frontend Port 5173 Already in Use**

```bash
# Find what's using it
lsof -i :5173

# Kill it
kill -9 <PID>
```

---

## 📊 **Data Issues**

### **"No reports found" Error**

**Cause:** No analysis has been run yet

**Solution:**
```bash
# Run analysis first
curl -X POST http://localhost:8000/api/v1/analyze/run

# Wait 1-2 minutes (quick mode)
# Then check:
curl http://localhost:8000/api/v1/reports/latest
```

---

## 🧪 **Quick Health Check**

Run these commands to verify everything:

```bash
# 1. Check MongoDB
mongosh --eval "db.version()"

# 2. Check Ollama
curl http://localhost:11434

# 3. Check Backend
curl http://localhost:8000/api/v1/health

# 4. Check Frontend
curl http://localhost:5173
# Should return HTML

# 5. Test auth
curl -X POST http://localhost:8000/api/v1/auth/demo | jq
```

---

## 🔄 **Complete Reset (Nuclear Option)**

If nothing works, start fresh:

```bash
# 1. Stop everything
pkill -f uvicorn
pkill -f vite
pkill -f mongod
pkill -f ollama

# 2. Clean backend
cd back-end
rm -rf .venv
uv sync

# 3. Clean frontend
cd ../front-end/Financial\ Dashboard\ UI\ Design/
rm -rf node_modules package-lock.json
npm install

# 4. Restart services
# Use start-all.sh or start manually
```

---

## 📝 **Check Logs**

### **Backend Logs**

If using `start-all.sh`:
```bash
tail -f backend.log
```

If running manually:
- Check terminal where backend is running

### **Frontend Logs**

If using `start-all.sh`:
```bash
tail -f frontend.log
```

If running manually:
- Check terminal where frontend is running

### **Browser Console**

1. Open Developer Tools (F12)
2. Check Console tab for errors
3. Check Network tab for failed requests

---

## 🎯 **Common Error Messages**

### **"ECONNREFUSED"**
Backend not running or wrong URL

**Fix:** Start backend, verify URL in .env

### **"401 Unauthorized"**
Missing or invalid JWT token

**Fix:** Login again to get new token

### **"404 Not Found"**
Wrong endpoint or route not registered

**Fix:** Check API endpoint spelling, verify routes are included in main.py

### **"500 Internal Server Error"**
Backend error - check backend logs

**Fix:** Look at backend terminal for stack trace

---

## 📚 **Getting Help**

1. **Check documentation:**
   - `DEV_QUICK_START.md` - Quick start guide
   - `MASTER_INTEGRATION_COMPLETE.md` - Complete overview
   - `READY_TO_LAUNCH.md` - Launch checklist

2. **Check logs:**
   - Backend: `backend.log` or terminal
   - Frontend: `frontend.log` or terminal
   - Browser: Developer Console (F12)

3. **Test individual services:**
   - Backend: `curl http://localhost:8000/api/v1/health`
   - Frontend: `curl http://localhost:5173`
   - MongoDB: `mongosh`
   - Ollama: `curl http://localhost:11434`

---

## ✅ **Verification Checklist**

- [ ] MongoDB running (port 27017)
- [ ] Ollama running (port 11434)
- [ ] Backend running (port 8000)
- [ ] Frontend running (port 5173)
- [ ] Backend .env exists
- [ ] Frontend .env exists
- [ ] Dependencies installed (uv sync + npm install)
- [ ] Health check passes
- [ ] Demo login works
- [ ] Browser can access frontend

---

**Still having issues? Check the specific error message above or run the health check commands!**

