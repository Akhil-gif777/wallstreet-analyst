"""
Agent 5: Stock Data Agent
Fetches price, volume, earnings, fundamentals for each ticker
"""

from typing import Dict, List
from datetime import datetime
import structlog

from app.services.market_data import get_market_data_service
from app.database.models import StockData

logger = structlog.get_logger()


class StockDataAgent:
    """Agent for fetching market data for stocks"""
    
    def __init__(self):
        self.market_data = get_market_data_service()
    
    async def execute(self, state: Dict) -> Dict:
        """
        Fetch stock data for all classified tickers.
        
        Args:
            state: LangGraph state with 'sector_classifications'
            
        Returns:
            Updated state with 'stock_data' key
        """
        logger.info("Starting stock data agent")
        
        classifications = state.get("sector_classifications", [])
        if not classifications:
            logger.warning("No classifications available")
            state["stock_data"] = {}
            return state
        
        try:
            # Get all tickers
            tickers = [c.get("ticker") for c in classifications if c.get("ticker")]
            unique_tickers = list(set(tickers))
            
            logger.info("Fetching stock data", count=len(unique_tickers))
            
            # Fetch data for all tickers
            stock_data_map = await self.market_data.fetch_multiple_stocks(
                tickers=unique_tickers,
                use_cache=True
            )
            
            # Convert to serializable format
            serializable_data = {}
            for ticker, data in stock_data_map.items():
                if data:
                    serializable_data[ticker] = data.model_dump()
                else:
                    serializable_data[ticker] = None
            
            successful = sum(1 for v in serializable_data.values() if v is not None)
            logger.info("Stock data fetch complete", total=len(unique_tickers), successful=successful)
            
            state["stock_data"] = serializable_data
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["stock_data_fetched"] = successful
            
            return state
            
        except Exception as e:
            logger.error("Stock data agent failed", error=str(e), exc_info=True)
            state["stock_data"] = {}
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "StockDataAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state


async def stock_data_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = StockDataAgent()
    return await agent.execute(state)

