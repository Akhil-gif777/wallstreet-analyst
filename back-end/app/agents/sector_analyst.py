"""
Agent 7: Sector Analyst (Macro Analysis)
Aggregates stock signals to assess overall sector sentiment and strength
"""

from typing import Dict, List, Any
from datetime import datetime
import statistics
import structlog

from app.database.models import SectorInsight
from app.database.mongo import get_collection

logger = structlog.get_logger()


class SectorAnalystAgent:
    """Agent for macro-level sector analysis"""
    
    async def execute(self, state: Dict) -> Dict:
        """
        Perform sector-level analysis by aggregating stock insights.
        
        Args:
            state: State with scored_stock_insights, sector_mappings, stock_data
            
        Returns:
            Updated state with 'sector_insights' key
        """
        logger.info("Starting sector analyst agent (macro)")
        
        try:
            # Use scored insights for quality-based aggregation
            scored_stock_insights = state.get("scored_stock_insights", [])
            sector_mappings = state.get("sector_mappings", [])
            stock_data = state.get("stock_data", {})
            
            if not scored_stock_insights:
                logger.warning("No scored stock insights for sector analysis")
                state["sector_insights"] = []
                return state
            
            # Extract insights with quality scores
            stock_insights = []
            for scored in scored_stock_insights:
                insight = scored.get("original_insight", {})
                # Attach final scores for aggregation
                insight["final_sentiment"] = scored.get("final_sentiment")
                insight["final_confidence"] = scored.get("final_confidence")
                stock_insights.append(insight)
            
            # Filter out low-quality insights before aggregation
            min_confidence = 0.6  # Quality threshold
            quality_insights = [
                i for i in stock_insights 
                if i.get("final_confidence", 0) >= min_confidence
            ]
            
            logger.info(
                "Filtered insights for sector analysis",
                total=len(stock_insights),
                quality=len(quality_insights),
                removed=len(stock_insights) - len(quality_insights)
            )
            
            if not quality_insights:
                logger.warning("No quality insights after filtering")
                state["sector_insights"] = []
                return state
            
            # Group quality insights by sector
            sector_groups = {}
            for insight in quality_insights:
                sector = insight.get("sector", "Unknown")
                if sector not in sector_groups:
                    sector_groups[sector] = []
                sector_groups[sector].append(insight)
            
            logger.info("Analyzing sectors", count=len(sector_groups))
            
            sector_insights = []
            
            for sector, insights in sector_groups.items():
                sector_insight = await self._analyze_sector(
                    sector=sector,
                    insights=insights,
                    stock_data=stock_data,
                    sector_mappings=sector_mappings
                )
                
                if sector_insight:
                    sector_insights.append(sector_insight)
            
            logger.info("Sector analysis complete", count=len(sector_insights))
            
            # Store insights with run_id
            collection = get_collection("sector_insights")
            stored_insights = []

            # Get run_id from metadata (generated at workflow start)
            run_id = state.get("metadata", {}).get("run_id")
            if not run_id:
                # Fallback: generate run_id if not present (shouldn't happen with updated workflow)
                logger.warning("run_id not found in metadata, generating fallback")
                run_id = datetime.utcnow().strftime("run_%Y%m%d_%H%M%S")
                # Ensure metadata exists and add run_id
                state.setdefault("metadata", {})["run_id"] = run_id

            logger.info("Storing sector insights", run_id=run_id, count=len(sector_insights))

            for insight_dict in sector_insights:
                try:
                    # Tag with run_id
                    insight_dict["run_id"] = run_id

                    result = await collection.insert_one(insight_dict)
                    insight_dict["id"] = str(result.inserted_id)
                    stored_insights.append(insight_dict)
                except Exception as e:
                    logger.warning("Failed to store sector insight",
                                 sector=insight_dict.get("sector"),
                                 error=str(e))

            # Clean up old runs (keep only last 10)
            try:
                all_run_ids = await collection.distinct("run_id")
                all_run_ids.sort(reverse=True)
                if len(all_run_ids) > 10:
                    old_run_ids = all_run_ids[10:]
                    delete_result = await collection.delete_many({"run_id": {"$in": old_run_ids}})
                    logger.info(f"Cleaned up {delete_result.deleted_count} old sector insights")
            except Exception as e:
                logger.warning("Failed to clean old sector run data", error=str(e))
            
            state["sector_insights"] = stored_insights
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["sector_insights_generated"] = len(stored_insights)
            
            return state
            
        except Exception as e:
            logger.error("Sector analyst failed", error=str(e), exc_info=True)
            state["sector_insights"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "SectorAnalystAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    async def _analyze_sector(
        self,
        sector: str,
        insights: List[Dict],
        stock_data: Dict,
        sector_mappings: List[Dict]
    ) -> Dict[str, Any]:
        """Analyze single sector"""
        
        if len(insights) < 1:
            return None
        
        # Calculate market-cap weighted sentiment using QUALITY scores
        sentiments = []
        confidences = []
        market_caps = []
        
        for insight in insights:
            ticker = insight.get("ticker")
            # Use final_sentiment and final_confidence from Sentiment Scorer
            sentiment = insight.get("final_sentiment", insight.get("sentiment", 0.0))
            confidence = insight.get("final_confidence", insight.get("micro_confidence", 0.5))
            
            # Get market cap for weighting
            ticker_data = stock_data.get(ticker)
            market_cap = 1.0  # Default weight
            if ticker_data and ticker_data.get("market_cap"):
                market_cap = ticker_data["market_cap"]
            
            sentiments.append(sentiment)
            confidences.append(confidence)
            market_caps.append(market_cap)
        
        # Calculate weighted average sentiment
        total_cap = sum(market_caps)
        if total_cap > 0:
            weights = [cap / total_cap for cap in market_caps]
            avg_sentiment = sum(s * w for s, w in zip(sentiments, weights))
        else:
            avg_sentiment = statistics.mean(sentiments)
        
        # Remove outliers (> 2 std dev)
        if len(sentiments) > 3:
            mean = statistics.mean(sentiments)
            stdev = statistics.stdev(sentiments)
            filtered_sentiments = [
                s for s in sentiments
                if abs(s - mean) <= 2 * stdev
            ]
            if filtered_sentiments:
                divergence_detected = len(filtered_sentiments) < len(sentiments)
            else:
                filtered_sentiments = sentiments
                divergence_detected = False
        else:
            filtered_sentiments = sentiments
            divergence_detected = False
        
        # Macro confidence
        avg_confidence = statistics.mean(confidences)
        
        # Adjust confidence based on coverage
        coverage_penalty = min(1.0, len(insights) / 5.0)  # Penalize if < 5 stocks
        macro_confidence = avg_confidence * coverage_penalty
        
        # Extract key drivers
        all_catalysts = [i.get("catalyst", "") for i in insights]
        key_drivers = list(set([c for c in all_catalysts if c]))[:5]
        
        # Get top contributing stocks
        top_stocks = sorted(
            insights,
            key=lambda x: abs(x.get("sentiment", 0.0)) * x.get("micro_confidence", 0.0),
            reverse=True
        )[:5]
        
        top_stocks_info = [
            {
                "ticker": s.get("ticker"),
                "contribution": abs(s.get("sentiment", 0.0)) * s.get("micro_confidence", 0.0) / 5.0
            }
            for s in top_stocks
        ]
        
        # Calculate market-cap weighted return
        returns = []
        caps = []
        for insight in insights:
            ticker = insight.get("ticker")
            ticker_data = stock_data.get(ticker)
            if ticker_data and ticker_data.get("price_change_pct") is not None:
                returns.append(ticker_data["price_change_pct"])
                caps.append(ticker_data.get("market_cap", 1.0))
        
        if returns and caps:
            total_cap = sum(caps)
            if total_cap > 0:
                weights = [c / total_cap for c in caps]
                weighted_return = sum(r * w for r, w in zip(returns, weights))
            else:
                weighted_return = statistics.mean(returns)
        else:
            weighted_return = 0.0
        
        # Determine outlook
        if avg_sentiment > 0.3:
            outlook = "bullish"
        elif avg_sentiment < -0.3:
            outlook = "bearish"
        else:
            outlook = "neutral"
        
        # Create sector insight
        insight = SectorInsight(
            sector=sector,
            avg_sentiment=avg_sentiment,
            macro_confidence=macro_confidence,
            key_drivers=key_drivers,
            top_stocks=top_stocks_info,
            etf_correlation=None,  # Would calculate with actual ETF data
            market_cap_weighted_return=weighted_return,
            divergence_detected=divergence_detected,
            sector_outlook=outlook
        )
        
        return insight.model_dump(exclude={"id"})


async def sector_analyst_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = SectorAnalystAgent()
    return await agent.execute(state)

