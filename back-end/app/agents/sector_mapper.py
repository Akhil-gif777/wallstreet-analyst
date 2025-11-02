"""
Agent 4: Sector-Stock Mapper
Maps sectors to related tickers (peers, competitors, supply chain)
"""

from typing import Dict, List
from datetime import datetime
import structlog

from app.database.models import SectorMapping
from app.utils.taxonomies import get_sector_etf, get_subsector_tickers
from app.services.market_data import get_market_data_service

logger = structlog.get_logger()


class SectorMapperAgent:
    """Agent for mapping sectors to related stocks"""
    
    def __init__(self):
        self.market_data = get_market_data_service()
        # Predefined sector mappings (simplified - would be in database in production)
        self.sector_ticker_map = self._build_sector_map()
    
    def _build_sector_map(self) -> Dict[str, List[str]]:
        """Build predefined sector-to-ticker mappings"""
        return {
            "Information Technology": [
                "AAPL", "MSFT", "NVDA", "AMD", "INTC", "AVGO", "QCOM", "TXN", "ADI",
                "CSCO", "ORCL", "CRM", "ADBE", "ACN", "IBM"
            ],
            "Energy": [
                "XOM", "CVX", "COP", "SLB", "EOG", "MPC", "VLO", "PSX", "OXY", "HAL"
            ],
            "Financials": [
                "JPM", "BAC", "WFC", "GS", "MS", "C", "BLK", "SCHW", "AXP", "USB"
            ],
            "Health Care": [
                "JNJ", "UNH", "PFE", "ABBV", "TMO", "MRK", "LLY", "DHR", "AMGN", "BMY"
            ],
            "Consumer Discretionary": [
                "AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "TGT", "LOW", "TJX", "BKNG"
            ],
            "Consumer Staples": [
                "WMT", "PG", "KO", "PEP", "COST", "MDLZ", "CL", "KMB", "GIS", "STZ"
            ],
            "Communication Services": [
                "GOOGL", "META", "DIS", "NFLX", "CMCSA", "VZ", "T", "TMUS", "CHTR"
            ],
            "Industrials": [
                "BA", "HON", "UPS", "RTX", "CAT", "LMT", "GE", "MMM", "DE", "UNP"
            ],
            "Materials": [
                "LIN", "APD", "SHW", "ECL", "FCX", "NEM", "DD", "DOW", "NUE"
            ],
            "Utilities": [
                "NEE", "DUK", "SO", "D", "AEP", "EXC", "SRE", "PEG", "XEL"
            ],
            "Real Estate": [
                "PLD", "AMT", "CCI", "EQIX", "PSA", "WELL", "DLR", "SBAC", "SPG"
            ]
        }
    
    async def execute(self, state: Dict) -> Dict:
        """
        Map sectors to related tickers.
        
        Args:
            state: LangGraph state with 'sector_classifications'
            
        Returns:
            Updated state with 'sector_mappings' key
        """
        logger.info("Starting sector mapper agent")
        
        classifications = state.get("sector_classifications", [])
        if not classifications:
            logger.warning("No classifications to map")
            state["sector_mappings"] = []
            return state
        
        try:
            # Get unique sectors
            sectors = set()
            for classification in classifications:
                sector = classification.get("primary_sector")
                if sector and sector != "Unknown":
                    sectors.add(sector)
            
            logger.info("Mapping sectors", count=len(sectors))
            
            mappings = []
            
            for sector in sectors:
                mapping = await self._map_sector(sector)
                if mapping:
                    mappings.append(mapping.model_dump())
            
            logger.info("Sector mapping complete", count=len(mappings))
            
            state["sector_mappings"] = mappings
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["sectors_mapped"] = len(mappings)
            
            return state
            
        except Exception as e:
            logger.error("Sector mapper failed", error=str(e), exc_info=True)
            state["sector_mappings"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "SectorMapperAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    async def _map_sector(self, sector: str) -> SectorMapping:
        """Map sector to related tickers"""
        
        # Get tickers for this sector
        related_tickers = self.sector_ticker_map.get(sector, [])
        
        # Build relationships (simplified - all as peers for now)
        ticker_relationships = {ticker: "peer" for ticker in related_tickers}
        
        # Get sector ETF
        sector_etf = get_sector_etf(sector)
        
        # Calculate market cap coverage (simplified to 0.7 for now)
        market_cap_coverage = 0.7
        
        return SectorMapping(
            sector=sector,
            related_tickers=related_tickers,
            ticker_relationships=ticker_relationships,
            sector_etf=sector_etf,
            market_cap_coverage=market_cap_coverage,
            last_updated=datetime.utcnow()
        )


async def sector_mapper_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = SectorMapperAgent()
    return await agent.execute(state)

