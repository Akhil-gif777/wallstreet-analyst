"""
Agent 10: Insight Aggregator
Deduplicates, ranks, and filters insights by confidence tier
"""

from typing import Dict, List
from datetime import datetime
import structlog

from app.database.models import AggregatedInsights, ScoredInsight
from app.utils.deduplication import deduplicate_insights, merge_similar_insights
from app.config import settings

logger = structlog.get_logger()


class InsightAggregatorAgent:
    """Agent for aggregating and ranking insights"""
    
    def __init__(self):
        self.min_confidence = settings.min_confidence_threshold
        self.high_confidence = settings.high_confidence_threshold
    
    async def execute(self, state: Dict) -> Dict:
        """
        Aggregate, deduplicate, and rank all insights.
        
        Args:
            state: State with scored_stock_insights, scored_sector_insights
            
        Returns:
            Updated state with 'aggregated_insights' key
        """
        logger.info("Starting insight aggregator agent")
        
        try:
            scored_stock = state.get("scored_stock_insights", [])
            sector_insights = state.get("sector_insights", [])
            
            # Extract insights from scored wrappers
            stock_insights = [
                s.get("original_insight")
                for s in scored_stock
                if s.get("original_insight")
            ]
            
            # Add final scores to insights
            # Attach final scores to stock insights
            for i, scored in enumerate(scored_stock):
                if i < len(stock_insights):
                    stock_insights[i]["final_sentiment"] = scored.get("final_sentiment")
                    stock_insights[i]["final_confidence"] = scored.get("final_confidence")
            
            # Sector insights already have quality-based scores from aggregation
            # No need to score them again
            
            logger.info(
                "Processing insights",
                stock_count=len(stock_insights)
            )
            
            # Deduplicate stock insights
            original_stock_count = len(stock_insights)
            unique_stock = deduplicate_insights(stock_insights, similarity_threshold=0.9)
            stock_duplicates_removed = original_stock_count - len(unique_stock)
            
            # Merge similar insights
            merged_stock = merge_similar_insights(unique_stock, similarity_threshold=0.75)
            
            # Filter by minimum confidence
            filtered_stock = [
                ins for ins in merged_stock
                if ins.get("final_confidence", ins.get("micro_confidence", 0)) >= self.min_confidence
            ]
            
            # Categorize stock insights by confidence tier
            high_confidence = []
            emerging_themes = []
            watchlist = []
            
            for insight in filtered_stock:
                confidence = insight.get("final_confidence", insight.get("micro_confidence", 0))
                
                # Convert to ScoredInsight wrapper
                scored_wrapper = {
                    "original_insight": insight,
                    "final_sentiment": insight.get("final_sentiment", insight.get("sentiment", 0)),
                    "final_confidence": confidence,
                    "score_breakdown": {},
                    "source_quality_score": 0.8,
                    "cross_validation_boost": 1.0,
                    "scored_at": datetime.utcnow()
                }
                
                if confidence >= self.high_confidence:
                    high_confidence.append(scored_wrapper)
                elif confidence >= 0.70:
                    emerging_themes.append(scored_wrapper)
                else:
                    watchlist.append(scored_wrapper)
            
            # Sort each tier by sentiment and FINAL confidence
            # Final confidence is more robust (accounts for source quality, recency, cross-validation)
            # This matches the sorting used in stocks section and sector drill-down
            def sort_key(scored_insight: Dict) -> tuple:
                # Use final_sentiment and final_confidence for more robust ranking
                sentiment = scored_insight.get("final_sentiment", 0.0)
                confidence = scored_insight.get("final_confidence", 0.5)
                # Return tuple for sorting: sentiment DESC, then confidence DESC
                return (sentiment, confidence)

            # Sort each tier
            high_confidence.sort(key=sort_key, reverse=True)
            emerging_themes.sort(key=sort_key, reverse=True)
            watchlist.sort(key=sort_key, reverse=True)
            
            # Create aggregated insights
            aggregated = AggregatedInsights(
                high_confidence=[ScoredInsight(**s) for s in high_confidence],
                emerging_themes=[ScoredInsight(**s) for s in emerging_themes],
                watchlist=[ScoredInsight(**s) for s in watchlist],
                total_insights_processed=original_stock_count,
                duplicates_removed=stock_duplicates_removed,
                conflicts_resolved=0  # Simplified for now
            )
            
            logger.info(
                "Insight aggregation complete",
                high_confidence=len(high_confidence),
                emerging=len(emerging_themes),
                watchlist=len(watchlist)
            )
            
            state["aggregated_insights"] = aggregated.model_dump()
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["high_confidence_insights"] = len(high_confidence)
            state["metadata"]["emerging_insights"] = len(emerging_themes)
            state["metadata"]["filtered_low_quality"] = original_stock_count - len(filtered_stock)
            
            return state
            
        except Exception as e:
            logger.error("Insight aggregator failed", error=str(e), exc_info=True)
            state["aggregated_insights"] = None
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "InsightAggregatorAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state


async def insight_aggregator_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = InsightAggregatorAgent()
    return await agent.execute(state)

