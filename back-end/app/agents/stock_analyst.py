"""
Agent 6: Stock Analyst (Micro Analysis)
Analyzes individual stock impact from catalyst + market data
"""

from typing import Dict, List, Any
from datetime import datetime, timedelta
import structlog

from app.database.models import StockInsight
from app.database.mongo import get_collection
from app.services.llm import get_llm_client
from app.config import settings

logger = structlog.get_logger()


class StockAnalystAgent:
    """Agent for micro-level stock analysis"""
    
    def __init__(self):
        self.llm = get_llm_client()
    
    async def execute(self, state: Dict) -> Dict:
        """
        Perform micro analysis for each stock with catalyst.
        
        Args:
            state: State with entities, stock_data, sector_classifications
            
        Returns:
            Updated state with 'stock_insights' key
        """
        logger.info("Starting stock analyst agent (micro)")
        
        try:
            # Gather data
            entities = state.get("entities", [])
            stock_data = state.get("stock_data", {})
            classifications = state.get("sector_classifications", [])
            articles = state.get("articles", [])
            
            if not entities or not stock_data:
                logger.warning("Insufficient data for stock analysis")
                state["stock_insights"] = []
                return state
            
            # Build ticker-to-sector map
            ticker_sector_map = {
                c["ticker"]: c["primary_sector"]
                for c in classifications
            }
            
            # Build ticker-to-articles map
            ticker_articles_map = {}
            for entity in entities:
                for ticker in entity.get("tickers", []):
                    if ticker not in ticker_articles_map:
                        ticker_articles_map[ticker] = []
                    ticker_articles_map[ticker].append(entity)
            
            # Check analysis config for max stocks limit
            analysis_config = state.get("analysis_config", {})
            max_stocks = analysis_config.get("max_stocks_to_analyze", len(ticker_articles_map))
            
            logger.info(
                "Stock analysis configuration",
                total_tickers=len(ticker_articles_map),
                max_to_analyze=max_stocks
            )
            
            insights = []
            analyzed_count = 0
            
            # Sort by number of mentions (most mentioned first)
            sorted_tickers = sorted(
                ticker_articles_map.items(),
                key=lambda x: len(x[1]),
                reverse=True
            )
            
            for ticker, related_entities in sorted_tickers:
                # Stop if we've reached the limit
                if analyzed_count >= max_stocks:
                    logger.info(
                        "Reached max stocks limit",
                        analyzed=analyzed_count,
                        limit=max_stocks
                    )
                    break
                
                # Skip if no stock data
                if ticker not in stock_data or stock_data[ticker] is None:
                    continue
                
                # Perform analysis
                insight = await self._analyze_stock(
                    ticker=ticker,
                    sector=ticker_sector_map.get(ticker, "Unknown"),
                    stock_data=stock_data[ticker],
                    related_entities=related_entities,
                    articles=articles
                )
                
                if insight:
                    insights.append(insight)
                    analyzed_count += 1
            
            logger.info("Stock analysis complete", count=len(insights))
            
            # Store insights with run_id for tracking
            insights_collection = get_collection("stock_insights")
            stored_insights = []

            # Get run_id from state metadata (generated at workflow start)
            run_id = state.get("metadata", {}).get("run_id")

            if not run_id:
                # Fallback: generate run_id if not present (shouldn't happen with updated workflow)
                logger.warning("run_id not found in metadata, generating fallback")
                run_id = datetime.utcnow().strftime("run_%Y%m%d_%H%M%S")
                # Add run_id to metadata for tracking
                state.setdefault("metadata", {})["run_id"] = run_id

            logger.info("Storing stock insights", run_id=run_id, count=len(insights))

            for insight_dict in insights:
                try:
                    # Tag each insight with run_id
                    insight_dict["run_id"] = run_id

                    # Insert new insight
                    result = await insights_collection.insert_one(insight_dict)
                    insight_dict["id"] = str(result.inserted_id)
                    stored_insights.append(insight_dict)
                except Exception as e:
                    logger.warning("Failed to store stock insight",
                                 ticker=insight_dict.get("ticker"),
                                 error=str(e))

            # Clean up old runs (keep only last 10 runs to avoid database bloat)
            try:
                # Get list of all unique run_ids, sorted by timestamp (newest first)
                all_run_ids = await insights_collection.distinct("run_id")
                # Sort them (run_YYYYMMDD_HHMMSS format sorts chronologically)
                all_run_ids.sort(reverse=True)

                # Delete insights from runs beyond the 10 most recent
                if len(all_run_ids) > 10:
                    old_run_ids = all_run_ids[10:]
                    delete_result = await insights_collection.delete_many({
                        "run_id": {"$in": old_run_ids}
                    })
                    logger.info(f"Cleaned up {delete_result.deleted_count} insights from {len(old_run_ids)} old runs")
            except Exception as e:
                logger.warning("Failed to clean old run data", error=str(e))
            
            state["stock_insights"] = stored_insights
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["stock_insights_generated"] = len(stored_insights)
            
            return state
            
        except Exception as e:
            logger.error("Stock analyst failed", error=str(e), exc_info=True)
            state["stock_insights"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "StockAnalystAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    async def _analyze_stock(
        self,
        ticker: str,
        sector: str,
        stock_data: Dict[str, Any],
        related_entities: List[Dict],
        articles: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze individual stock"""
        
        # Aggregate catalysts and themes
        all_themes = []
        catalyst_types = []
        article_ids = []
        
        for entity in related_entities:
            all_themes.extend(entity.get("themes", []))
            catalyst_types.append(entity.get("catalyst_type", "other"))
            article_ids.append(entity.get("article_id"))
        
        # Get primary catalyst
        catalyst = ", ".join(set(all_themes[:3]))  # Top 3 unique themes
        
        # Calculate time decay based on article freshness
        recency_weight = self._calculate_recency_weight(articles, article_ids)
        
        # Build analysis prompt
        prompt = self._build_analysis_prompt(
            ticker=ticker,
            sector=sector,
            stock_data=stock_data,
            catalyst=catalyst,
            themes=all_themes[:5]
        )
        
        try:
            # Get LLM reasoning
            response = await self.llm.generate_json(
                prompt=prompt,
                temperature=0.5
            )
            
            reasoning = response.get("reasoning", "")
            sentiment = float(response.get("sentiment", 0.0))
            sentiment = max(-1.0, min(1.0, sentiment))
            
            confidence = float(response.get("confidence", 0.5))
            confidence = max(0.0, min(1.0, confidence * recency_weight))
            
            price_impact = response.get("price_impact", "neutral")
            related_stocks = response.get("related_stocks", [])
            
            # Create insight
            insight = StockInsight(
                ticker=ticker,
                sector=sector,
                catalyst=catalyst,
                reasoning=reasoning,
                sentiment=sentiment,
                micro_confidence=confidence,
                price_impact_estimate=price_impact,
                related_stocks=related_stocks,
                supporting_articles=article_ids
            )
            
            return insight.model_dump(exclude={"id"})
            
        except Exception as e:
            logger.error("Stock analysis failed", ticker=ticker, error=str(e))
            return None
    
    def _build_analysis_prompt(
        self,
        ticker: str,
        sector: str,
        stock_data: Dict,
        catalyst: str,
        themes: List[str]
    ) -> str:
        """Build prompt for stock analysis"""
        return f"""Analyze the stock {ticker} ({sector} sector) based on the following:

**Catalyst**: {catalyst}

**Key Themes**: {", ".join(themes)}

**Market Data**:
- Current Price: ${stock_data.get('price', 0):.2f}
- Price Change: {stock_data.get('price_change_pct', 0):.2f}%
- Volume Change: {stock_data.get('volume_change_pct', 0):.2f}%
- P/E Ratio: {stock_data.get('pe_ratio', 'N/A')}

Provide your analysis as JSON:
{{
  "reasoning": "Detailed 2-3 sentence explanation of how the catalyst impacts the stock",
  "sentiment": 0.75,  # -1.0 (very bearish) to +1.0 (very bullish)
  "confidence": 0.85,  # 0.0 to 1.0
  "price_impact": "strong_positive",  # strong_positive, moderate_positive, neutral, moderate_negative, strong_negative
  "related_stocks": ["TICKER1", "TICKER2"]  # 0-3 related tickers that may be affected
}}

Analysis:"""
    
    def _calculate_recency_weight(self, articles: List[Dict], article_ids: List[str]) -> float:
        """Calculate weight based on article recency"""
        if not articles or not article_ids:
            return 1.0
        
        # Find most recent article
        most_recent = None
        for article in articles:
            if article.get("id") in article_ids:
                pub_date = article.get("published_at")
                if pub_date:
                    if isinstance(pub_date, str):
                        pub_date = datetime.fromisoformat(pub_date.replace("Z", "+00:00"))
                    
                    # Ensure both datetimes are timezone-naive for comparison
                    if hasattr(pub_date, 'tzinfo') and pub_date.tzinfo is not None:
                        pub_date = pub_date.replace(tzinfo=None)
                    
                    if most_recent is None:
                        most_recent = pub_date
                    else:
                        # Ensure most_recent is also naive
                        if hasattr(most_recent, 'tzinfo') and most_recent.tzinfo is not None:
                            most_recent = most_recent.replace(tzinfo=None)
                        
                        if pub_date > most_recent:
                            most_recent = pub_date
        
        if most_recent is None:
            return 0.7
        
        # Calculate age in hours (use naive datetime for both)
        now_naive = datetime.utcnow()
        age_hours = (now_naive - most_recent).total_seconds() / 3600
        
        # Apply time decay
        if age_hours <= 24:
            return settings.recency_24h_weight
        elif age_hours <= 48:
            return settings.recency_48h_weight
        else:
            return settings.recency_72h_weight


async def stock_analyst_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = StockAnalystAgent()
    return await agent.execute(state)

