"""
Agent 8: Market Fusion
Synthesizes all sectors into unified market narrative
"""

from typing import Dict, List
from datetime import datetime
import statistics
import structlog

from app.database.models import MarketNarrative
from app.services.llm import get_llm_client

logger = structlog.get_logger()


class MarketFusionAgent:
    """Agent for synthesizing market-wide narrative"""
    
    def __init__(self):
        self.llm = get_llm_client()
    
    async def execute(self, state: Dict) -> Dict:
        """
        Create unified market narrative from sector insights.
        
        Args:
            state: State with sector_insights
            
        Returns:
            Updated state with 'market_narrative' key
        """
        logger.info("Starting market fusion agent")
        
        try:
            sector_insights = state.get("sector_insights", [])
            
            if not sector_insights:
                logger.warning("No sector insights for market fusion")
                state["market_narrative"] = None
                return state
            
            # Analyze market regime
            market_regime = self._detect_market_regime(sector_insights)
            
            # Extract dominant themes
            dominant_themes = self._extract_dominant_themes(sector_insights)
            
            # Rank sectors
            sector_rankings = self._rank_sectors(sector_insights)
            
            # Calculate market breadth
            market_breadth = self._calculate_market_breadth(sector_insights)
            
            # Generate narrative summary using LLM
            narrative_summary = await self._generate_narrative(
                sector_insights=sector_insights,
                market_regime=market_regime,
                dominant_themes=dominant_themes
            )
            
            # Create market narrative
            narrative = MarketNarrative(
                market_regime=market_regime,
                dominant_themes=dominant_themes,
                sector_rankings=sector_rankings,
                cross_sector_correlations={},  # Simplified for now
                narrative_summary=narrative_summary,
                market_breadth=market_breadth
            )
            
            logger.info("Market fusion complete", regime=market_regime)
            
            state["market_narrative"] = narrative.model_dump()
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["market_regime"] = market_regime
            
            return state
            
        except Exception as e:
            logger.error("Market fusion failed", error=str(e), exc_info=True)
            state["market_narrative"] = None
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "MarketFusionAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    def _detect_market_regime(self, sector_insights: List[Dict]) -> str:
        """Detect overall market regime"""
        positive_sectors = sum(1 for s in sector_insights if s.get("avg_sentiment", 0) > 0.2)
        negative_sectors = sum(1 for s in sector_insights if s.get("avg_sentiment", 0) < -0.2)
        total_sectors = len(sector_insights)
        
        positive_pct = positive_sectors / total_sectors if total_sectors > 0 else 0
        negative_pct = negative_sectors / total_sectors if total_sectors > 0 else 0
        
        # Detect regime
        if positive_pct > 0.7:
            return "risk_on"
        elif negative_pct > 0.7:
            return "risk_off"
        elif positive_pct > 0.4 and negative_pct < 0.3:
            return "rotation"
        elif positive_pct > 0.3 and negative_pct > 0.3:
            return "mixed"
        else:
            return "uncertain"
    
    def _extract_dominant_themes(self, sector_insights: List[Dict]) -> List[str]:
        """Extract top cross-sector themes"""
        all_drivers = []
        
        for sector in sector_insights:
            drivers = sector.get("key_drivers", [])
            all_drivers.extend(drivers)
        
        # Count frequency
        theme_counts = {}
        for driver in all_drivers:
            theme_counts[driver] = theme_counts.get(driver, 0) + 1
        
        # Sort by frequency and take top 5
        sorted_themes = sorted(theme_counts.items(), key=lambda x: x[1], reverse=True)
        dominant_themes = [theme for theme, count in sorted_themes[:5]]
        
        return dominant_themes
    
    def _rank_sectors(self, sector_insights: List[Dict]) -> List[Dict]:
        """Rank sectors by strength"""
        ranked = []
        
        for sector in sector_insights:
            score = (
                sector.get("avg_sentiment", 0.0) * 0.6 +
                sector.get("macro_confidence", 0.0) * 0.4
            )
            
            ranked.append({
                "sector": sector.get("sector"),
                "sentiment": sector.get("avg_sentiment"),
                "score": score
            })
        
        # Sort by score
        ranked.sort(key=lambda x: x["score"], reverse=True)
        
        # Add ranks
        for i, item in enumerate(ranked, 1):
            item["rank"] = i
        
        return ranked
    
    def _calculate_market_breadth(self, sector_insights: List[Dict]) -> float:
        """Calculate percentage of sectors with positive sentiment"""
        if not sector_insights:
            return 0.0
        
        positive_count = sum(1 for s in sector_insights if s.get("avg_sentiment", 0) > 0)
        return positive_count / len(sector_insights)
    
    async def _generate_narrative(
        self,
        sector_insights: List[Dict],
        market_regime: str,
        dominant_themes: List[str]
    ) -> str:
        """Generate narrative summary using LLM"""
        
        # Build context
        sector_summaries = []
        for sector in sector_insights:
            summary = f"{sector.get('sector')}: {sector.get('sector_outlook')} (sentiment: {sector.get('avg_sentiment', 0):.2f})"
            sector_summaries.append(summary)
        
        prompt = f"""Write a 2-3 paragraph market analysis summary based on this data:

**Market Regime**: {market_regime}

**Dominant Themes**: {", ".join(dominant_themes)}

**Sector Performance**:
{chr(10).join(sector_summaries)}

Write a professional market analyst summary that:
1. Describes the overall market direction
2. Explains which sectors are leading/lagging and why
3. Highlights key themes driving market movements

Keep it concise, factual, and professional. No bullet points."""
        
        try:
            narrative = await self.llm.generate(
                prompt=prompt,
                temperature=0.6
            )
            
            return narrative.strip()
            
        except Exception as e:
            logger.error("Narrative generation failed", error=str(e))
            # Fallback to template
            return f"Market regime is {market_regime}. Key themes include {', '.join(dominant_themes)}."


async def market_fusion_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = MarketFusionAgent()
    return await agent.execute(state)

