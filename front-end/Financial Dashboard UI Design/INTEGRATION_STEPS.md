# 🚀 Integration Steps - Getting Started

## Prerequisites

1. **Backend running** on `http://localhost:8000`
2. **MongoDB running** on `mongodb://localhost:27017`
3. **Ollama running** with llama3.1:8b model

---

## Step 1: Install Dependencies

```bash
cd front-end/Financial\ Dashboard\ UI\ Design/
npm install
```

This will install the new dependencies:
- `axios` - HTTP client
- `@tanstack/react-query` - Data fetching and caching
- `date-fns` - Date formatting

---

## Step 2: Create Environment File

Create `.env` file in the frontend root:

```bash
# In: front-end/Financial Dashboard UI Design/
echo "VITE_API_BASE_URL=http://localhost:8000" > .env
echo "VITE_ENV=development" >> .env
```

---

## Step 3: Test Backend Connection

Before integrating, make sure your backend is accessible:

```bash
# Test health endpoint
curl http://localhost:8000/api/v1/health

# Expected response:
# {
#   "status": "healthy",
#   "mongodb": "up",
#   "ollama": "up",
#   "timestamp": "2024-01-15T14:30:00.000Z"
# }
```

---

## Step 4: Start Both Services

### Terminal 1: Start Backend
```bash
cd back-end
uv run uvicorn app.main:app --reload
```

### Terminal 2: Start Frontend
```bash
cd front-end/Financial\ Dashboard\ UI\ Design/
npm run dev
```

The frontend should open at: `http://localhost:5173`

---

## Step 5: Component Integration Pattern

### Example: Update MarketOverview Component

**Original (with mock data):**
```tsx
// MarketOverview.tsx
const marketRegime = 'RISK_ON';
const marketBreadth = 67;
```

**Updated (with real data):**
```tsx
// MarketOverview.tsx
import { useLatestReport } from '../hooks/useMarketData';

export function MarketOverview() {
  const { report, isLoading, error } = useLatestReport();
  
  if (isLoading) return <LoadingSkeleton />;
  if (error) return <ErrorState />;
  
  const marketRegime = report?.market_regime || 'unknown';
  const marketBreadth = report?.market_breadth || 0;
  
  // ... rest of component
}
```

---

## Step 6: Replace Components One by One

### Phase 1: Core Dashboard ✅

1. **MarketOverview** → Use `useLatestReport()` hook
   - File: `src/components/MarketOverview.tsx`
   - Replace with: `src/components/MarketOverviewWithData.tsx` (example provided)

2. **StockInsightsCard** → Use `report.top_stock_insights`
   - File: `src/components/StockInsightsCard.tsx`
   - Data: From latest report

3. **SectorPerformanceCard** → Use `report.sector_rankings`
   - File: `src/components/SectorPerformanceCard.tsx`
   - Data: From latest report

4. **DominantThemesCard** → Use `report.dominant_themes`
   - File: `src/components/DominantThemesCard.tsx`
   - Data: From latest report

### Phase 2: Detail Views

5. **StockDetailView** → Use `useStockInsights(ticker)` hook
   - File: `src/components/StockDetailView.tsx`

6. **SectorDetailView** → Use `useSectorInsights(sector)` hook
   - File: `src/components/SectorDetailView.tsx`

### Phase 3: Reports

7. **ReportsView** → Query historical reports
   - File: `src/components/ReportsView.tsx`
   - Use: `reportsApi.getByDate(date)`

---

## Step 7: Handle Loading & Error States

### Loading State Pattern
```tsx
if (isLoading) {
  return (
    <Card>
      <CardContent className="p-6">
        <div className="space-y-4">
          <div className="h-8 w-48 animate-pulse rounded bg-slate-200" />
          <div className="h-8 w-32 animate-pulse rounded bg-slate-200" />
        </div>
      </CardContent>
    </Card>
  );
}
```

### Error State Pattern
```tsx
if (error) {
  return (
    <Alert variant="destructive">
      <AlertCircle className="h-4 w-4" />
      <AlertDescription>
        Failed to load data. Please check if backend is running.
        <Button onClick={refetch}>Retry</Button>
      </AlertDescription>
    </Alert>
  );
}
```

---

## Step 8: Test the Integration

### Manual Testing Checklist

1. ✅ **Backend Connection**
   - Open browser console (F12)
   - Check for CORS errors
   - Verify API calls in Network tab

2. ✅ **Data Loading**
   - Dashboard loads without errors
   - Data appears correctly
   - Loading states work

3. ✅ **Run Analysis**
   - Click "Run Analysis" button
   - Status changes to "Running"
   - Dashboard updates when complete

4. ✅ **Detail Views**
   - Click on a stock ticker
   - Verify data loads
   - Back button works

5. ✅ **Error Handling**
   - Stop backend
   - Verify error messages appear
   - Start backend
   - Verify retry works

---

## Step 9: Common Issues & Solutions

### Issue 1: CORS Error
```
Access to XMLHttpRequest has been blocked by CORS policy
```

**Solution:**
- Backend already has CORS enabled in `back-end/app/main.py`
- Make sure backend is running on port 8000
- Check `VITE_API_BASE_URL` in `.env`

### Issue 2: No Data Available
```
Failed to load market data
```

**Solution:**
```bash
# Run analysis first to generate data
curl -X POST http://localhost:8000/api/v1/analyze/run

# Wait ~5-10 minutes for analysis to complete
# Then check latest report
curl http://localhost:8000/api/v1/reports/latest
```

### Issue 3: Type Errors
```
Property 'sentiment' does not exist on type
```

**Solution:**
- Make sure all type definitions are in `src/api/types.ts`
- Check that transformations are applied in `src/api/utils.ts`
- Backend returns 0-1, frontend displays 0-100 (multiply by 100)

### Issue 4: Stale Data
```
Data doesn't update after running analysis
```

**Solution:**
```tsx
// Manually invalidate cache
const queryClient = useQueryClient();
queryClient.invalidateQueries({ queryKey: ['reports', 'latest'] });
```

---

## Step 10: Verify Everything Works

### Success Criteria ✅

1. Dashboard loads with real data
2. "Run Analysis" button triggers backend
3. Loading states appear correctly
4. Error messages are helpful
5. Data updates automatically when analysis completes
6. Stock and sector detail pages work
7. No console errors
8. Network calls visible in DevTools

---

## Next Steps After Integration

### Enhancements to Add:

1. **Toast Notifications**
   - Use `sonner` (already installed)
   - Show success/error messages

2. **WebSocket for Real-time Updates**
   - Replace polling with WebSocket
   - Instant updates when analysis completes

3. **Pagination**
   - Add to stocks/sectors lists
   - Improve performance with large datasets

4. **Advanced Filters**
   - Save filter preferences
   - Multiple filter combinations

5. **Export Functionality**
   - Download reports as PDF/Excel
   - Share insights via link

---

## Need Help?

### Quick Debug Commands

```bash
# Check if backend is running
curl http://localhost:8000/

# Check health
curl http://localhost:8000/api/v1/health

# Get latest report
curl http://localhost:8000/api/v1/reports/latest

# Check analysis status
curl http://localhost:8000/api/v1/analyze/status

# Run analysis
curl -X POST http://localhost:8000/api/v1/analyze/run
```

### Check Frontend Console

Open browser DevTools (F12) → Console tab:
- Look for red errors
- Check Network tab for failed requests
- Verify API base URL is correct

---

## 📚 Reference Files

- **API Client**: `src/api/client.ts`
- **Type Definitions**: `src/api/types.ts`
- **Utilities**: `src/api/utils.ts`
- **React Query Hooks**: `src/hooks/useMarketData.ts`
- **Example Component**: `src/components/MarketOverviewWithData.tsx`
- **Integration Guide**: `FRONTEND_INTEGRATION_GUIDE.md`

---

## 🎉 You're Ready to Integrate!

Start with **MarketOverview** component using the example provided, then move to other components following the same pattern.

**Happy coding! 🚀**

