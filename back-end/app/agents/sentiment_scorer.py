"""
Agent 9: Sentiment & Confidence Scorer
Quantifies sentiment and assigns confidence weights based on multiple factors
"""

from typing import Dict, List, Any
from datetime import datetime
import structlog

from app.database.models import ScoredInsight
from app.config import settings

logger = structlog.get_logger()


class SentimentScorerAgent:
    """Agent for scoring sentiment and confidence"""
    
    def __init__(self):
        self.source_weights = settings.source_weights
    
    async def execute(self, state: Dict) -> Dict:
        """
        Score all insights with enhanced sentiment and confidence.
        
        Args:
            state: State with stock_insights, articles
            
        Returns:
            Updated state with scored stock insights
        """
        logger.info("Starting sentiment scorer agent")
        
        try:
            stock_insights = state.get("stock_insights", [])
            articles = state.get("articles", [])
            
            # Score stock insights
            scored_stock_insights = []
            for insight in stock_insights:
                scored = self._score_insight(insight, articles, "stock")
                scored_stock_insights.append(scored.model_dump())

            logger.info(
                "Sentiment scoring complete",
                stock_count=len(scored_stock_insights)
            )

            # UPDATE: Write final_sentiment and final_confidence back to database
            # This ensures stocks section queries get the same scores as dashboard
            from app.database.mongo import get_collection
            insights_collection = get_collection("stock_insights")

            for scored in scored_stock_insights:
                original = scored.get("original_insight", {})
                # The 'id' field is the string representation of MongoDB's _id
                insight_id = original.get("id")

                if insight_id:
                    try:
                        from bson import ObjectId
                        result = await insights_collection.update_one(
                            {"_id": ObjectId(insight_id)},
                            {"$set": {
                                "final_sentiment": scored.get("final_sentiment"),
                                "final_confidence": scored.get("final_confidence")
                            }}
                        )
                        if result.modified_count > 0:
                            logger.debug("Updated insight with final scores",
                                       ticker=original.get("ticker"))
                    except Exception as e:
                        logger.warning("Failed to update insight with final scores",
                                     ticker=original.get("ticker"),
                                     insight_id=insight_id,
                                     error=str(e))

            # Store scored insights for downstream agents
            state["scored_stock_insights"] = scored_stock_insights

            # Also keep original for reference
            state["stock_insights_raw"] = stock_insights
            
            return state
            
        except Exception as e:
            logger.error("Sentiment scorer failed", error=str(e), exc_info=True)
            state["scored_stock_insights"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "SentimentScorerAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    def _score_insight(
        self,
        insight: Dict[str, Any],
        articles: List[Dict],
        insight_type: str
    ) -> ScoredInsight:
        """Score individual insight"""
        
        # Get base values
        if insight_type == "stock":
            base_sentiment = insight.get("sentiment", 0.0)
            base_confidence = insight.get("micro_confidence", 0.5)
            article_ids = insight.get("supporting_articles", [])
        else:  # sector
            base_sentiment = insight.get("avg_sentiment", 0.0)
            base_confidence = insight.get("macro_confidence", 0.5)
            article_ids = []
        
        # Calculate source quality score
        source_quality = self._calculate_source_quality(articles, article_ids)
        
        # Calculate recency decay
        recency_decay = self._calculate_recency_decay(articles, article_ids)
        
        # Calculate cross-validation boost
        cross_validation = self._calculate_cross_validation(articles, article_ids)
        
        # Final confidence calculation
        final_confidence = base_confidence * source_quality * recency_decay * cross_validation
        final_confidence = min(1.0, final_confidence)  # Cap at 1.0

        # Sentiment remains unchanged - source quality affects confidence, not sentiment
        # The sentiment of the news is what it is, regardless of source quality
        final_sentiment = base_sentiment
        
        # Score breakdown
        score_breakdown = {
            "base_confidence": base_confidence,
            "source_weight": source_quality,
            "recency_decay": recency_decay,
            "cross_validation_boost": cross_validation
        }
        
        return ScoredInsight(
            original_insight=insight,
            final_sentiment=final_sentiment,
            final_confidence=final_confidence,
            score_breakdown=score_breakdown,
            source_quality_score=source_quality,
            cross_validation_boost=cross_validation
        )
    
    def _calculate_source_quality(
        self,
        articles: List[Dict],
        article_ids: List[str]
    ) -> float:
        """Calculate average source quality for supporting articles"""
        if not article_ids or not articles:
            return 0.7  # Default moderate quality
        
        qualities = []
        
        for article in articles:
            if article.get("id") in article_ids:
                source = article.get("source", "unknown")
                weight = settings.get_source_weight(source)
                qualities.append(weight)
        
        if not qualities:
            return 0.7
        
        return sum(qualities) / len(qualities)
    
    def _calculate_recency_decay(
        self,
        articles: List[Dict],
        article_ids: List[str]
    ) -> float:
        """Calculate time decay based on article age"""
        if not article_ids or not articles:
            return 1.0
        
        most_recent = None
        
        for article in articles:
            if article.get("id") in article_ids:
                pub_date = article.get("published_at")
                if pub_date:
                    if isinstance(pub_date, str):
                        pub_date = datetime.fromisoformat(pub_date.replace("Z", "+00:00"))
                    if most_recent is None or pub_date > most_recent:
                        most_recent = pub_date
        
        if most_recent is None:
            return 0.7
        
        # Calculate age in hours (ensure naive datetimes)
        if hasattr(most_recent, 'tzinfo') and most_recent.tzinfo is not None:
            most_recent = most_recent.replace(tzinfo=None)
        
        now_naive = datetime.utcnow()
        age_hours = (now_naive - most_recent).total_seconds() / 3600
        
        # Apply decay
        if age_hours <= 24:
            return settings.recency_24h_weight
        elif age_hours <= 48:
            return settings.recency_48h_weight
        else:
            return settings.recency_72h_weight
    
    def _calculate_cross_validation(
        self,
        articles: List[Dict],
        article_ids: List[str]
    ) -> float:
        """Calculate boost if multiple sources agree"""
        if not article_ids:
            return 1.0
        
        # Count unique sources
        sources = set()
        for article in articles:
            if article.get("id") in article_ids:
                sources.add(article.get("source", "unknown"))
        
        source_count = len(sources)
        
        # Boost based on number of sources
        if source_count >= 3:
            return 1.2  # 20% boost
        elif source_count == 2:
            return 1.1  # 10% boost
        else:
            return 1.0  # No boost


async def sentiment_scorer_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = SentimentScorerAgent()
    return await agent.execute(state)

