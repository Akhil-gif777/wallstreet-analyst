"""
Agent 3: Sector Classifier
Validates extracted sectors against GICS taxonomy, handles multi-sector companies
"""

from typing import Dict, List
from datetime import datetime
import structlog

from app.database.models import SectorClassification
from app.utils.taxonomies import validate_sector, classify_ticker_sector, get_industry_groups
from app.services.llm import get_llm_client

logger = structlog.get_logger()


class SectorClassifierAgent:
    """Agent for validating and classifying sectors"""
    
    def __init__(self):
        self.llm = get_llm_client()
    
    async def execute(self, state: Dict) -> Dict:
        """
        Classify tickers into sectors with confidence scores.
        
        Args:
            state: LangGraph state with 'entities' key
            
        Returns:
            Updated state with 'sector_classifications' key
        """
        logger.info("Starting sector classifier agent")
        
        entities = state.get("entities", [])
        if not entities:
            logger.warning("No entities to classify")
            state["sector_classifications"] = []
            return state
        
        try:
            # Collect all unique tickers
            all_tickers = set()
            ticker_to_sectors = {}  # Ticker -> list of mentioned sectors
            
            for entity in entities:
                tickers = entity.get("tickers", [])
                sectors = entity.get("sectors", [])
                
                for ticker in tickers:
                    all_tickers.add(ticker)
                    if ticker not in ticker_to_sectors:
                        ticker_to_sectors[ticker] = []
                    ticker_to_sectors[ticker].extend(sectors)
            
            logger.info("Classifying tickers", count=len(all_tickers))
            
            classifications = []
            
            for ticker in all_tickers:
                mentioned_sectors = ticker_to_sectors.get(ticker, [])
                classification = await self._classify_ticker(ticker, mentioned_sectors)
                if classification:
                    classifications.append(classification.model_dump())
            
            logger.info("Classification complete", count=len(classifications))
            
            state["sector_classifications"] = classifications
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["tickers_classified"] = len(classifications)
            
            return state
            
        except Exception as e:
            logger.error("Sector classifier failed", error=str(e), exc_info=True)
            state["sector_classifications"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "SectorClassifierAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    async def _classify_ticker(
        self,
        ticker: str,
        mentioned_sectors: List[str]
    ) -> SectorClassification:
        """Classify single ticker"""
        
        # Try hardcoded mapping first
        known_sector = classify_ticker_sector(ticker)
        
        if known_sector:
            # Validate against GICS
            is_valid, normalized = validate_sector(known_sector)
            
            if is_valid:
                industry_groups = get_industry_groups(normalized)
                primary_industry = industry_groups[0] if industry_groups else "Unknown"
                
                return SectorClassification(
                    ticker=ticker,
                    primary_sector=normalized,
                    secondary_sectors=[],
                    industry_group=primary_industry,
                    classification_method="gics_lookup",
                    confidence=1.0,
                    is_multi_sector=False
                )
        
        # Use mentioned sectors if available
        if mentioned_sectors:
            # Take most frequently mentioned sector
            sector_counts = {}
            for sector in mentioned_sectors:
                is_valid, normalized = validate_sector(sector)
                if is_valid:
                    sector_counts[normalized] = sector_counts.get(normalized, 0) + 1
            
            if sector_counts:
                primary = max(sector_counts, key=sector_counts.get)
                secondaries = [s for s in sector_counts.keys() if s != primary]
                
                industry_groups = get_industry_groups(primary)
                primary_industry = industry_groups[0] if industry_groups else "Unknown"
                
                return SectorClassification(
                    ticker=ticker,
                    primary_sector=primary,
                    secondary_sectors=secondaries,
                    industry_group=primary_industry,
                    classification_method="hybrid",
                    confidence=0.8,
                    is_multi_sector=len(secondaries) > 0
                )
        
        # Fallback to LLM inference
        try:
            sector = await self._llm_classify_ticker(ticker)
            if sector:
                is_valid, normalized = validate_sector(sector)
                if is_valid:
                    industry_groups = get_industry_groups(normalized)
                    primary_industry = industry_groups[0] if industry_groups else "Unknown"
                    
                    return SectorClassification(
                        ticker=ticker,
                        primary_sector=normalized,
                        secondary_sectors=[],
                        industry_group=primary_industry,
                        classification_method="llm_inference",
                        confidence=0.6,
                        is_multi_sector=False
                    )
        except Exception as e:
            logger.warning("LLM classification failed", ticker=ticker, error=str(e))
        
        # Default fallback
        return SectorClassification(
            ticker=ticker,
            primary_sector="Unknown",
            secondary_sectors=[],
            industry_group="Unknown",
            classification_method="llm_inference",
            confidence=0.3,
            is_multi_sector=False
        )
    
    async def _llm_classify_ticker(self, ticker: str) -> str:
        """Use LLM to classify ticker into sector"""
        from app.utils.taxonomies import GICS_SECTORS
        
        sectors_list = ", ".join(GICS_SECTORS.keys())
        
        prompt = f"""What GICS sector does the stock ticker {ticker} belong to?

Choose EXACTLY ONE from this list: {sectors_list}

Respond with ONLY the sector name, nothing else."""
        
        try:
            response = await self.llm.generate(
                prompt=prompt,
                temperature=0.1
            )
            
            sector = response.strip()
            return sector
            
        except Exception as e:
            logger.error("LLM sector classification failed", ticker=ticker, error=str(e))
            return None


async def sector_classifier_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = SectorClassifierAgent()
    return await agent.execute(state)

