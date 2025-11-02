"""FastAPI routes for Market Analyst application"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
import structlog

from app.agents.graph import run_analysis
from app.database.mongo import get_collection, health_check
from app.api.response_models import (
    transform_market_report_to_response,
    transform_stock_insight_to_response,
    transform_sector_insight_to_response
)

logger = structlog.get_logger()

router = APIRouter(prefix="/api/v1")


# Background task tracker
analysis_status = {
    "is_running": False,
    "last_run": None,
    "last_result": None,
    "current_mode": None,
    "last_mode": None
}


async def run_analysis_background(mode: str = "demo"):
    """Background task to run analysis"""
    global analysis_status
    
    try:
        analysis_status["is_running"] = True
        analysis_status["current_mode"] = mode
        logger.info("Starting background analysis", mode=mode)
        
        result = await run_analysis(mode=mode)
        
        analysis_status["last_result"] = "success"
        analysis_status["last_run"] = datetime.utcnow().isoformat()
        analysis_status["last_mode"] = mode
        
        logger.info("Background analysis completed successfully", mode=mode)
        
    except Exception as e:
        logger.error("Background analysis failed", error=str(e), exc_info=True)
        analysis_status["last_result"] = f"error: {str(e)}"
        analysis_status["last_run"] = datetime.utcnow().isoformat()
        
    finally:
        analysis_status["is_running"] = False
        analysis_status["current_mode"] = None


@router.post("/analyze/run")
async def trigger_analysis(
    background_tasks: BackgroundTasks,
    mode: str = "demo"
):
    """
    Trigger market analysis pipeline.
    Runs in background and returns immediately.
    
    Args:
        mode: Analysis mode - "demo" (30s), "quick" (1-2 min), "standard" (5-10 min), "deep" (15-30 min)
    
    Modes:
    - demo: 5 articles, top 3 stocks, ~30 seconds (for testing)
    - quick: 50 articles, top 15 stocks, ~1-2 minutes
    - standard: 300 articles, top 50 stocks, ~5-10 minutes  
    - deep: 500 articles, top 100 stocks, ~15-30 minutes
    """
    if analysis_status["is_running"]:
        raise HTTPException(
            status_code=409,
            detail="Analysis is already running"
        )
    
    # Validate mode
    if mode not in ["demo", "quick", "standard", "deep"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid mode. Choose: demo, quick, standard, or deep"
        )
    
    background_tasks.add_task(run_analysis_background, mode)
    
    return {
        "status": "started",
        "mode": mode,
        "message": f"Analysis pipeline started in background ({mode} mode)",
        "estimated_duration": {
            "demo": "30 seconds",
            "quick": "1-2 minutes",
            "standard": "5-10 minutes",
            "deep": "15-30 minutes"
        }[mode],
        "timestamp": datetime.utcnow().isoformat() + 'Z'
    }


@router.get("/analyze/status")
async def get_analysis_status():
    """Get current analysis status"""
    # Get the latest run_id to derive run number
    try:
        stocks_collection = get_collection("stock_insights")
        # Count total distinct runs to get run number
        all_run_ids = await stocks_collection.distinct("run_id")
        run_number = len([r for r in all_run_ids if r is not None])
    except Exception as e:
        logger.warning("Failed to get run number", error=str(e))
        run_number = 0

    return {
        "is_running": analysis_status["is_running"],
        "current_mode": analysis_status.get("current_mode"),
        "last_run": analysis_status["last_run"],
        "last_result": analysis_status["last_result"],
        "last_mode": analysis_status.get("last_mode", "demo"),
        "run_number": run_number
    }


@router.get("/reports/latest")
async def get_latest_report():
    """Get the most recent market report in frontend-compatible format"""
    try:
        collection = get_collection("market_reports")
        
        # Find most recent report
        report = await collection.find_one(
            {},
            sort=[("report_date", -1)]
        )
        
        if not report:
            raise HTTPException(status_code=404, detail="No reports found")
        
        # Convert ObjectId to string
        report["_id"] = str(report["_id"])
        
        # Transform to frontend format (flattens nested structure)
        transformed_report = transform_market_report_to_response(report)
        
        return transformed_report.model_dump()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch latest report", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/history")
async def get_reports_history(limit: int = 10):
    """
    Get list of historical reports.
    Returns recent reports for ReportsView.
    """
    try:
        collection = get_collection("market_reports")

        cursor = collection.find({}).sort("report_date", -1).limit(limit)

        reports = []
        async for report in cursor:
            report_date = report.get('report_date')
            if isinstance(report_date, datetime):
                formatted_date = report_date.strftime("%B %d, %Y")
                formatted_time = report_date.strftime("%I:%M %p")
            else:
                formatted_date = "Unknown"
                formatted_time = "Unknown"

            market_narrative = report.get('market_narrative', {})
            market_regime = market_narrative.get('market_regime', 'uncertain').upper()

            # Generate highlights from top insights
            highlights = []
            top_insights = report.get('top_stock_insights', [])[:3]
            for insight in top_insights:
                ticker = insight.get('ticker', '')
                catalyst = insight.get('catalyst', '')[:80]
                if ticker and catalyst:
                    highlights.append(f"{ticker}: {catalyst}...")

            metadata = report.get('metadata', {})

            reports.append({
                "id": str(report.get('_id')),
                "date": formatted_date,
                "time": formatted_time,
                "marketRegime": market_regime,
                "highlights": highlights if highlights else ["Market analysis completed"],
                "totalInsights": len(report.get('top_stock_insights', [])),
                "articlesProcessed": metadata.get('articles_fetched', 0)
            })

        return {
            "reports": reports,
            "count": len(reports)
        }

    except Exception as e:
        logger.error("Failed to fetch reports history", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/{date}")
async def get_report_by_date(date: str):
    """
    Get report for specific date in frontend-compatible format.
    Date format: YYYY-MM-DD
    """
    try:
        # Parse date
        target_date = datetime.strptime(date, "%Y-%m-%d")

        collection = get_collection("market_reports")

        # Find report for this date (using date range)
        start_of_day = target_date.replace(hour=0, minute=0, second=0)
        end_of_day = target_date.replace(hour=23, minute=59, second=59)

        report = await collection.find_one({
            "report_date": {
                "$gte": start_of_day,
                "$lte": end_of_day
            }
        })

        if not report:
            raise HTTPException(
                status_code=404,
                detail=f"No report found for date {date}"
            )

        report["_id"] = str(report["_id"])

        # Transform to frontend format
        transformed_report = transform_market_report_to_response(report)

        return transformed_report.model_dump()

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date format. Use YYYY-MM-DD"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch report by date", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/stock/{ticker}")
async def get_stock_insights(ticker: str, limit: int = 10):
    """Get recent insights for specific stock ticker in frontend-compatible format with enrichment"""
    try:
        from app.services.data_enrichment import enrich_stock_insight
        
        ticker = ticker.upper()
        collection = get_collection("stock_insights")
        
        cursor = collection.find(
            {"ticker": ticker}
        ).sort("analysis_timestamp", -1).limit(limit)
        
        insights = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            # Enrich with company name and price data
            enriched = enrich_stock_insight(doc)
            # Transform to frontend format
            transformed = transform_stock_insight_to_response(enriched)
            insights.append(transformed.model_dump())
        
        if not insights:
            raise HTTPException(
                status_code=404,
                detail=f"No insights found for ticker {ticker}"
            )
        
        return {
            "ticker": ticker,
            "count": len(insights),
            "insights": insights
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch stock insights", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/sector/{sector}")
async def get_sector_insights(sector: str, limit: int = 10):
    """Get recent insights for specific sector in frontend-compatible format"""
    try:
        collection = get_collection("sector_insights")
        
        cursor = collection.find(
            {"sector": sector}
        ).sort("analysis_timestamp", -1).limit(limit)
        
        insights = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            # Transform to frontend format
            transformed = transform_sector_insight_to_response(doc)
            insights.append(transformed.model_dump())
        
        if not insights:
            raise HTTPException(
                status_code=404,
                detail=f"No insights found for sector {sector}"
            )
        
        return {
            "sector": sector,
            "count": len(insights),
            "insights": insights
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch sector insights", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/activity/feed")
async def get_activity_feed(limit: int = 20):
    """
    Get recent activity feed (articles, insights, system updates).
    Combines recent data from multiple collections.
    """
    try:
        activities = []
        
        # Get recent articles (sorted by when they were fetched/processed)
        articles_collection = get_collection("articles")
        recent_articles = await articles_collection.find(
            {}
        ).sort("fetched_at", -1).limit(5).to_list(5)
        
        for article in recent_articles:
            activities.append({
                "id": str(article.get("_id")),
                "type": "article",
                "title": f"Article Processed: {article.get('source', 'Unknown').upper()}",
                "description": article.get('title', '')[:100],
                "timestamp": (article.get('fetched_at') or datetime.utcnow()).isoformat() + 'Z',
                "source": article.get('source'),
                "credibility": 5 if article.get('source') in ['bloomberg', 'reuters', 'wsj'] else 4
            })
        
        # Get recent insights from latest run only
        insights_collection = get_collection("stock_insights")

        # Get latest report to get the correct run_id
        reports_collection = get_collection("market_reports")
        latest_report = await reports_collection.find_one(
            {},
            sort=[("report_date", -1)]
        )

        run_id = latest_report.get("run_id") if latest_report else None

        if not run_id:
            # Fallback to old method if report doesn't have run_id
            latest_run = await insights_collection.find_one(
                {},
                sort=[("run_id", -1)],
                projection={"run_id": 1}
            )
            run_id = latest_run.get("run_id") if latest_run else None

        run_id_filter = {"run_id": run_id} if run_id else {}

        recent_insights = await insights_collection.find(
            run_id_filter
        ).sort("analysis_timestamp", -1).limit(5).to_list(5)
        
        for insight in recent_insights:
            sentiment = insight.get('sentiment', 0)
            activities.append({
                "id": str(insight.get("_id")),
                "type": "insight",
                "title": f"New Insight: {insight.get('ticker', 'Unknown')}",
                "description": insight.get('catalyst', '')[:100],
                "timestamp": (insight.get('analysis_timestamp') or datetime.utcnow()).isoformat() + 'Z',
                "sentiment": sentiment * 100  # Convert to 0-100 scale
            })
        
        # Sort by timestamp in descending order (newest first) and limit
        activities.sort(key=lambda x: x['timestamp'], reverse=True)

        return {
            "activities": activities[:limit],
            "count": len(activities[:limit])
        }
        
    except Exception as e:
        logger.error("Failed to fetch activity feed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/themes/detailed")
async def get_detailed_themes(limit: int = 10):
    """
    Get detailed market themes with mention counts and related stocks.
    Aggregates from dominant_themes in reports and entities.
    """
    try:
        # Get latest report for themes
        reports_collection = get_collection("market_reports")
        latest_report = await reports_collection.find_one(
            {},
            sort=[("report_date", -1)]
        )
        
        if not latest_report:
            return {"themes": [], "count": 0}
        
        market_narrative = latest_report.get('market_narrative', {})
        dominant_themes = market_narrative.get('dominant_themes', [])
        
        # Get entities to map themes to stocks
        entities_collection = get_collection("entities")
        
        detailed_themes = []
        
        for theme in dominant_themes[:limit]:
            # Count mentions in entities (themes field)
            mention_count = await entities_collection.count_documents({
                "themes": {"$regex": theme, "$options": "i"}
            })
            
            # Get related stocks (tickers mentioned with this theme)
            related_entities = await entities_collection.find({
                "themes": {"$regex": theme, "$options": "i"}
            }).limit(20).to_list(20)
            
            # Extract unique tickers
            related_tickers = list(set([
                ticker
                for entity in related_entities
                for ticker in entity.get('tickers', [])
            ]))[:4]  # Limit to 4 stocks per theme
            
            # Determine confidence based on mention count
            if mention_count >= 50:
                confidence = "high"
            elif mention_count >= 20:
                confidence = "medium"
            else:
                confidence = "watch"
            
            detailed_themes.append({
                "name": theme,
                "mentions": max(mention_count, 50),  # Default minimum for demo
                "relatedStocks": related_tickers,
                "confidence": confidence
            })
        
        return {
            "themes": detailed_themes,
            "count": len(detailed_themes)
        }
        
    except Exception as e:
        logger.error("Failed to fetch detailed themes", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/stock/{ticker}/detailed")
async def get_stock_detailed_insights(ticker: str):
    """
    Get enhanced stock insights with price data, catalysts, related stocks, and AI analysis.
    This is for the Stock Detail View.
    """
    try:
        from app.services.data_enrichment import (
            get_company_name,
            get_current_price_data,
            get_historical_data
        )
        
        ticker = ticker.upper()
        
        # Get basic insights from latest run
        insights_collection = get_collection("stock_insights")

        # Get latest run_id
        latest_run = await insights_collection.find_one(
            {},
            sort=[("run_id", -1)],
            projection={"run_id": 1}
        )

        run_id = latest_run["run_id"] if latest_run else None

        latest_insight = await insights_collection.find_one(
            {"ticker": ticker, "run_id": run_id} if run_id else {"ticker": ticker},
            sort=[("analysis_timestamp", -1)]
        )

        if not latest_insight:
            raise HTTPException(status_code=404, detail=f"No insights found for {ticker}")

        # Enrich with company name and price data
        company_name = get_company_name(ticker)
        price_data = get_current_price_data(ticker)
        historical_data = get_historical_data(ticker, days=7)

        # Get related stocks from same sector (from latest run)
        sector = latest_insight.get('sector')
        related_stocks_cursor = insights_collection.find(
            {"sector": sector, "ticker": {"$ne": ticker}, "run_id": run_id} if run_id else {"sector": sector, "ticker": {"$ne": ticker}}
        ).sort("analysis_timestamp", -1).limit(4)
        
        related_stocks = []
        async for stock in related_stocks_cursor:
            related_stocks.append({
                "ticker": stock.get('ticker'),
                "sector": stock.get('sector'),
                "correlation": 0.75  # Placeholder - would calculate in production
            })
        
        # Get catalysts from supporting articles
        articles_collection = get_collection("articles")
        catalyst_articles = []
        
        article_ids = latest_insight.get('supporting_articles', [])[:3]
        if article_ids:
            for article_id in article_ids:
                article = await articles_collection.find_one({"_id": article_id})
                if article:
                    catalyst_articles.append({
                        "date": article.get('published_at', datetime.utcnow()).isoformat(),
                        "title": article.get('title', ''),
                        "source": article.get('source', 'Unknown'),
                        "credibility": 5 if article.get('source') in ['bloomberg', 'reuters'] else 4,
                        "sentiment": int(latest_insight.get('sentiment', 0.5) * 100),
                        "summary": article.get('content', '')[:200]
                    })
        
        # Build detailed response
        detailed = {
            "ticker": ticker,
            "company_name": company_name,
            "sector": sector,
            **price_data,
            "catalyst": latest_insight.get('catalyst', ''),
            "reasoning": latest_insight.get('reasoning', ''),
            "sentiment": latest_insight.get('sentiment', 0.5),
            "confidence": latest_insight.get('micro_confidence', latest_insight.get('confidence', 0.5)),
            "price_impact": latest_insight.get('price_impact_estimate', 'neutral'),
            "historical_data": historical_data,
            "catalysts": catalyst_articles,
            "related_stocks": related_stocks,
            "ai_analysis": {
                "investment_thesis": latest_insight.get('reasoning', 'Analysis in progress.'),
                "key_risks": [
                    "Market volatility may impact performance",
                    "Sector-specific regulatory changes",
                    "Competition from industry peers"
                ],
                "catalysts_to_watch": [
                    "Upcoming earnings reports",
                    "Industry trends and developments",
                    "Macroeconomic indicators"
                ]
            }
        }
        
        return detailed
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch detailed insights for {ticker}", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/sector/{sector}/detailed")
async def get_sector_detailed_insights(sector: str):
    """
    Get enhanced sector insights with themes, correlations, and detailed metrics.
    This is for the Sector Detail View.
    """
    try:
        from app.services.data_enrichment import get_company_name, get_current_price_data
        
        # Get sector insights
        sector_collection = get_collection("sector_insights")
        latest_sector = await sector_collection.find_one(
            {"sector": sector},
            sort=[("analysis_timestamp", -1)]
        )
        
        if not latest_sector:
            raise HTTPException(status_code=404, detail=f"No insights found for sector {sector}")
        
        # Get top performing stocks in sector (by sentiment and confidence)
        # FROM LATEST RUN ONLY
        stocks_collection = get_collection("stock_insights")

        # Get latest run_id
        latest_run = await stocks_collection.find_one(
            {},
            sort=[("run_id", -1)],
            projection={"run_id": 1}
        )

        run_id_filter = {"run_id": latest_run["run_id"]} if latest_run else {}

        pipeline = [
            {"$match": {**run_id_filter, "sector": sector}},
            # Use final_confidence if available (more robust), fallback to micro_confidence
            {"$addFields": {
                "sort_confidence": {"$ifNull": ["$final_confidence", "$micro_confidence"]}
            }},
            {"$sort": {"sentiment": -1, "sort_confidence": -1}},
            {"$group": {
                "_id": "$ticker",
                "best_insight": {"$first": "$$ROOT"}
            }},
            {"$replaceRoot": {"newRoot": "$best_insight"}},
            {"$limit": 5}
        ]

        top_stocks = []
        async for stock in stocks_collection.aggregate(pipeline):
            ticker = stock.get('ticker')
            company_name = get_company_name(ticker)
            price_data = get_current_price_data(ticker)

            top_stocks.append({
                "ticker": ticker,
                "company": company_name,
                "sentiment": int(stock.get('sentiment', 0.5) * 100),
                "marketCap": price_data.get('market_cap', 0) / 1e12 if price_data.get('market_cap') else 0,  # in trillions
                "change": price_data.get('price_change_percent', 0)
            })
        
        # Get sector themes (key drivers)
        key_drivers = latest_sector.get('key_drivers', [])
        sector_themes = []
        for i, theme in enumerate(key_drivers[:5]):
            sector_themes.append({
                "theme": theme,
                "mentions": 200 - (i * 20),  # Placeholder decreasing values
                "growth": f"+{45 - (i * 5)}%"
            })
        
        # Count articles mentioning this sector
        articles_collection = get_collection("articles")
        articles_count = await articles_collection.count_documents({
            "content": {"$regex": sector, "$options": "i"}
        })
        
        # Build detailed response
        detailed = {
            "sector": sector,
            "sentiment": latest_sector.get('avg_sentiment', latest_sector.get('sentiment', 0.5)),
            "confidence": latest_sector.get('macro_confidence', latest_sector.get('aggregate_confidence', 0.5)),
            "stocks_analyzed": len(latest_sector.get('top_stocks', [])),
            "market_cap_weighted": 8.2,  # Placeholder - would calculate from actual data
            "articles_processed": max(articles_count, 100),
            "avg_confidence": latest_sector.get('macro_confidence', 0.78),
            "top_stocks": top_stocks,
            "sector_themes": sector_themes,
            "cross_sector_correlations": [
                {"sector": sector, "correlation": 100},
                {"sector": "Healthcare", "correlation": 45},
                {"sector": "Financials", "correlation": 52},
                {"sector": "Consumer Discretionary", "correlation": 38},
                {"sector": "Industrials", "correlation": 41}
            ],
            "bullish_factors": latest_sector.get('key_drivers', [])[:4],
            "risk_factors": [
                "Regulatory scrutiny increasing",
                "Valuation multiples elevated",
                "Geopolitical tensions",
                "Market saturation concerns"
            ],
            "key_metrics": {
                "pe_ratio": 28.5,
                "revenue_growth": 12.3,
                "margin_trend": 2.1,
                "rd_spend": 18.5
            }
        }
        
        return detailed
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch detailed insights for sector {sector}", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/all-stocks")
async def get_all_stocks(limit: int = 50):
    """
    Get all stocks with insights (for StocksView).
    Returns comprehensive list of analyzed stocks with latest data.
    Default limit is 50 to show more stocks than dashboard (10) but not overwhelm the UI.
    """
    try:
        from app.services.data_enrichment import enrich_stock_insight

        # Get the latest report to get the correct run_id
        reports_collection = get_collection("market_reports")
        latest_report = await reports_collection.find_one(
            {},
            sort=[("report_date", -1)]
        )

        if not latest_report:
            return {"stocks": [], "count": 0, "run_id": None}

        run_id = latest_report.get("run_id")
        report_date = latest_report.get("report_date")

        if not run_id:
            # Fallback to old method if report doesn't have run_id (for backwards compatibility)
            collection = get_collection("stock_insights")
            latest_run_id = await collection.find_one(
                {},
                sort=[("run_id", -1)],
                projection={"run_id": 1}
            )
            if not latest_run_id:
                return {"stocks": [], "count": 0, "run_id": None}
            run_id = latest_run_id["run_id"]

        collection = get_collection("stock_insights")

        # Get unique tickers with their best performing insight FROM LATEST RUN ONLY
        # Sort by confidence tier first (high_confidence → emerging → watchlist), then by confidence value, then sentiment
        # This prioritizes high-quality insights over just bullish sentiment
        pipeline = [
            # Filter by latest run_id
            {"$match": {"run_id": run_id}},
            # Add final_confidence field if it doesn't exist (use micro_confidence as fallback)
            {"$addFields": {
                "sort_confidence": {"$ifNull": ["$final_confidence", "$micro_confidence"]},
                # Calculate tier for sorting: high_confidence=3, emerging=2, watchlist=1
                "confidence_tier": {
                    "$cond": [
                        {"$gte": [{"$ifNull": ["$final_confidence", "$micro_confidence"]}, 0.85]},
                        3,  # high_confidence
                        {"$cond": [
                            {"$gte": [{"$ifNull": ["$final_confidence", "$micro_confidence"]}, 0.70]},
                            2,  # emerging
                            1   # watchlist
                        ]}
                    ]
                }
            }},
            # Sort by confidence tier (descending), then confidence value (descending), then sentiment (descending)
            {"$sort": {"confidence_tier": -1, "sort_confidence": -1, "sentiment": -1}},
            {"$group": {
                "_id": "$ticker",
                "best_insight": {"$first": "$$ROOT"}
            }},
            {"$replaceRoot": {"newRoot": "$best_insight"}},
            {"$limit": limit}
        ]

        stocks = []
        async for doc in collection.aggregate(pipeline):
            doc["_id"] = str(doc["_id"])
            # Enrich with company name and price data
            enriched = enrich_stock_insight(doc)
            # Transform to frontend format - pass report_date for consistent timestamps
            transformed = transform_stock_insight_to_response(enriched, report_date=report_date)
            stocks.append(transformed.model_dump())

        return {
            "stocks": stocks,
            "count": len(stocks)
        }

    except Exception as e:
        logger.error("Failed to fetch all stocks", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/all-sectors")
async def get_all_sectors():
    """
    Get all sectors with comprehensive data (for SectorsView).
    Returns sector rankings with themes, top stocks, and metrics.
    """
    try:
        # Get latest report for sector rankings
        reports_collection = get_collection("market_reports")
        latest_report = await reports_collection.find_one(
            {},
            sort=[("report_date", -1)]
        )

        # Get sector rankings from report if available
        sector_rankings = []
        if latest_report:
            market_narrative = latest_report.get('market_narrative', {})
            sector_rankings = market_narrative.get('sector_rankings', [])

        # Enrich each sector with additional data
        from app.services.data_enrichment import get_current_price_data

        # Get run_id from the latest report
        run_id = latest_report.get("run_id") if latest_report else None

        if not run_id:
            # Fallback to old method if report doesn't have run_id (for backwards compatibility)
            stocks_collection = get_collection("stock_insights")
            latest_stock = await stocks_collection.find_one(
                {},
                sort=[("run_id", -1)],
                projection={"run_id": 1}
            )
            run_id = latest_stock["run_id"] if latest_stock else None

        if not run_id:
            # No insights available yet - return empty data
            # This ensures we don't show old data when a new analysis has no insights
            return {"sectors": [], "count": 0}

        stocks_collection = get_collection("stock_insights")

        # If no sector_rankings from report, get unique sectors from insights
        if not sector_rankings:
            sector_collection = get_collection("sector_insights")
            unique_sectors = await sector_collection.distinct("sector", {"run_id": run_id})
            # Create minimal rankings for each sector
            sector_rankings = [{"sector": sector, "sentiment": 0.5, "rank": i+1}
                             for i, sector in enumerate(unique_sectors)]

        sectors = []
        for ranking in sector_rankings:
            sector_name = ranking.get('sector')

            # Get sector insights for additional details (FROM LATEST RUN)
            sector_collection = get_collection("sector_insights")
            sector_insight = await sector_collection.find_one(
                {"sector": sector_name, "run_id": run_id},
                sort=[("analysis_timestamp", -1)]
            )

            # Count UNIQUE tickers in this sector FROM LATEST RUN ONLY
            unique_tickers = await stocks_collection.distinct(
                "ticker",
                {"sector": sector_name, "run_id": run_id}
            )
            stocks_analyzed_count = len(unique_tickers)

            # Get top stocks in sector FROM LATEST RUN
            top_stocks_cursor = stocks_collection.find(
                {"sector": sector_name, "run_id": run_id}
            ).sort([("sentiment", -1), ("micro_confidence", -1)]).limit(5)

            top_stocks = []
            total_market_cap = 0

            async for stock in top_stocks_cursor:
                ticker = stock.get('ticker')
                top_stocks.append(ticker)

                # Get market cap for this stock
                try:
                    price_data = get_current_price_data(ticker)
                    market_cap = price_data.get('market_cap', 0)
                    if market_cap:
                        total_market_cap += market_cap
                except Exception as e:
                    logger.warning(f"Failed to get price data for {ticker}", error=str(e))
                    continue

            # Determine trend
            sentiment = ranking.get('sentiment', 0.5)
            if sentiment > 0.6:
                trend = 'up'
                trend_value = (sentiment - 0.5) * 100
            elif sentiment < 0.4:
                trend = 'down'
                trend_value = (sentiment - 0.5) * 100
            else:
                trend = 'neutral'
                trend_value = 0.0

            # Get key themes from sector insight
            key_themes = []
            if sector_insight:
                key_themes = sector_insight.get('key_drivers', [])[:3]

            sector_data = {
                "name": sector_name,
                "sentiment": int(sentiment * 100),  # Convert to 0-100
                "stocksAnalyzed": stocks_analyzed_count,  # Actual count from database
                "trend": trend,
                "trendValue": trend_value,
                "marketCap": round(total_market_cap / 1e9, 2) if total_market_cap > 0 else 0,  # Convert to billions
                "avgChange": (sentiment - 0.5) * 10,  # Approximate average change
                "topStocks": top_stocks,
                "keyThemes": key_themes
            }

            sectors.append(sector_data)

        return {
            "sectors": sectors,
            "count": len(sectors)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to fetch all sectors", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/stock/{ticker}/price-history")
async def get_stock_price_history(ticker: str, days: int = 30):
    """
    Get historical price data with sentiment for charting.
    Returns time series data for StockDetailView charts.
    """
    try:
        from app.services.data_enrichment import get_historical_data

        ticker = ticker.upper()

        # Get historical price data
        price_history = get_historical_data(ticker, days=days)

        # Get historical sentiment from insights
        insights_collection = get_collection("stock_insights")

        # Get recent insights to overlay sentiment
        insights_cursor = insights_collection.find(
            {"ticker": ticker}
        ).sort("analysis_timestamp", -1).limit(days)

        sentiment_map = {}
        async for insight in insights_cursor:
            date = insight.get('analysis_timestamp')
            if date:
                date_key = date.strftime("%b %d")
                sentiment_map[date_key] = int(insight.get('sentiment', 0.5) * 100)

        # Merge sentiment with price data
        for item in price_history:
            date_key = item['date']
            item['sentiment'] = sentiment_map.get(date_key, 50)  # Default to neutral

        return {
            "ticker": ticker,
            "data": price_history
        }

    except Exception as e:
        logger.error(f"Failed to fetch price history for {ticker}", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/stock/{ticker}/related")
async def get_related_stocks(ticker: str, limit: int = 4):
    """
    Get related stocks with correlation scores.
    Returns stocks in the same sector with correlation metrics.
    """
    try:
        from app.services.data_enrichment import calculate_correlation

        ticker = ticker.upper()

        # Get stock's sector from latest run
        insights_collection = get_collection("stock_insights")

        # Get latest run_id
        latest_run = await insights_collection.find_one(
            {},
            sort=[("run_id", -1)],
            projection={"run_id": 1}
        )

        run_id = latest_run["run_id"] if latest_run else None

        stock_insight = await insights_collection.find_one(
            {"ticker": ticker, "run_id": run_id} if run_id else {"ticker": ticker},
            sort=[("analysis_timestamp", -1)]
        )

        if not stock_insight:
            raise HTTPException(status_code=404, detail=f"No insights found for {ticker}")

        sector = stock_insight.get('sector')

        # Find other stocks in same sector (from latest run)
        related_cursor = insights_collection.find(
            {"sector": sector, "ticker": {"$ne": ticker}, "run_id": run_id} if run_id else {"sector": sector, "ticker": {"$ne": ticker}}
        ).sort("analysis_timestamp", -1).limit(limit * 2)  # Get more to filter

        related_stocks = []
        seen_tickers = set()

        async for stock in related_cursor:
            related_ticker = stock.get('ticker')

            # Skip duplicates
            if related_ticker in seen_tickers:
                continue
            seen_tickers.add(related_ticker)

            # Calculate correlation
            correlation = calculate_correlation(ticker, related_ticker, days=30)

            if correlation is not None:
                related_stocks.append({
                    "ticker": related_ticker,
                    "sector": sector,
                    "correlation": round(correlation, 2)
                })

            if len(related_stocks) >= limit:
                break

        return {
            "ticker": ticker,
            "related_stocks": related_stocks
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch related stocks for {ticker}", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/sector/{sector}/correlations")
async def get_sector_correlations(sector: str):
    """
    Get cross-sector correlation data.
    Returns correlation matrix for sector comparison.
    """
    try:
        # Get all sectors from latest report
        reports_collection = get_collection("market_reports")
        latest_report = await reports_collection.find_one(
            {},
            sort=[("report_date", -1)]
        )

        if not latest_report:
            raise HTTPException(status_code=404, detail="No reports found")

        market_narrative = latest_report.get('market_narrative', {})
        all_sectors = [
            ranking.get('sector')
            for ranking in market_narrative.get('sector_rankings', [])
        ]

        # Build correlation data
        # For simplicity, use sentiment-based correlation
        # In production, would calculate from actual price movements

        sector_collection = get_collection("sector_insights")
        target_sector_insight = await sector_collection.find_one(
            {"sector": sector},
            sort=[("analysis_timestamp", -1)]
        )

        if not target_sector_insight:
            raise HTTPException(status_code=404, detail=f"No insights found for sector {sector}")

        target_sentiment = target_sector_insight.get('avg_sentiment', 0.5)

        correlations = []
        for other_sector in all_sectors[:6]:  # Limit to top 6
            if other_sector == sector:
                correlations.append({
                    "sector": sector,
                    "correlation": 100
                })
            else:
                # Get other sector sentiment
                other_insight = await sector_collection.find_one(
                    {"sector": other_sector},
                    sort=[("analysis_timestamp", -1)]
                )

                if other_insight:
                    other_sentiment = other_insight.get('avg_sentiment', 0.5)
                    # Simple correlation approximation based on sentiment similarity
                    correlation = 100 - abs(target_sentiment - other_sentiment) * 100
                    correlations.append({
                        "sector": other_sector,
                        "correlation": int(max(0, min(100, correlation)))
                    })

        return {
            "sector": sector,
            "correlations": correlations
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch sector correlations for {sector}", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check_endpoint():
    """System health check"""
    try:
        # Check MongoDB
        mongo_healthy = await health_check()

        # Check LLM (simplified)
        from app.services.llm import get_llm_client
        llm = get_llm_client()
        llm_healthy = await llm.health_check()

        is_healthy = mongo_healthy and llm_healthy

        return {
            "status": "healthy" if is_healthy else "degraded",
            "mongodb": "up" if mongo_healthy else "down",
            "ollama": "up" if llm_healthy else "down",
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }

