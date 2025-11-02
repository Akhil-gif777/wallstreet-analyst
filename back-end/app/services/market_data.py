"""Market data service using yfinance and FMP as backup"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
import asyncio
from collections import defaultdict

import yfinance as yf
import pandas as pd
import structlog
import aiohttp
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.database.models import StockData
from app.utils.validators import is_valid_ticker, validate_price, validate_percentage

logger = structlog.get_logger()


class MarketDataService:
    """Service for fetching market data from multiple sources"""
    
    def __init__(self):
        self.fmp_api_key = settings.fmp_api_key
        self.fmp_base_url = "https://financialmodelingprep.com/api/v3"
        self.cache: Dict[str, Tuple[StockData, datetime]] = {}
        self.cache_ttl = timedelta(minutes=settings.cache_ttl_minutes)
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def _get_from_cache(self, ticker: str) -> Optional[StockData]:
        """Get stock data from cache if not expired"""
        if ticker in self.cache:
            data, timestamp = self.cache[ticker]
            if datetime.utcnow() - timestamp < self.cache_ttl:
                logger.debug("Cache hit", ticker=ticker)
                return data
        return None
    
    def _add_to_cache(self, ticker: str, data: StockData):
        """Add stock data to cache"""
        self.cache[ticker] = (data, datetime.utcnow())
    
    async def fetch_stock_data(
        self,
        ticker: str,
        use_cache: bool = True
    ) -> Optional[StockData]:
        """
        Fetch comprehensive stock data for a ticker.
        Tries yfinance first, falls back to FMP if needed.
        
        Args:
            ticker: Stock ticker symbol
            use_cache: Whether to use cached data
            
        Returns:
            StockData object or None if fetch fails
        """
        if not is_valid_ticker(ticker):
            logger.warning("Invalid ticker format", ticker=ticker)
            return None
        
        # Check cache
        if use_cache:
            cached = self._get_from_cache(ticker)
            if cached:
                return cached
        
        logger.info("Fetching stock data", ticker=ticker)
        
        # Try yfinance first
        stock_data = await self._fetch_yfinance(ticker)
        
        # Fallback to FMP if yfinance fails
        if stock_data is None:
            logger.info("yfinance failed, trying FMP", ticker=ticker)
            stock_data = await self._fetch_fmp(ticker)
        
        # Cache if successful
        if stock_data and use_cache:
            self._add_to_cache(ticker, stock_data)
        
        return stock_data
    
    async def _fetch_yfinance(self, ticker: str) -> Optional[StockData]:
        """Fetch data using yfinance"""
        try:
            # Run in executor since yfinance is synchronous
            loop = asyncio.get_event_loop()
            stock_data = await loop.run_in_executor(
                None,
                self._fetch_yfinance_sync,
                ticker
            )
            
            return stock_data
            
        except Exception as e:
            logger.error("yfinance fetch failed", ticker=ticker, error=str(e))
            return None
    
    def _fetch_yfinance_sync(self, ticker: str) -> Optional[StockData]:
        """Synchronous yfinance fetch"""
        try:
            stock = yf.Ticker(ticker)
            
            # Get current info
            info = stock.info
            
            # Get historical data (last 31 days for volume comparison)
            hist = stock.history(period="1mo")
            
            if hist.empty or not info:
                logger.warning("No data from yfinance", ticker=ticker)
                return None
            
            # Get latest price data
            latest = hist.iloc[-1]
            current_price = latest["Close"]
            current_volume = latest["Volume"]
            
            # Calculate price change % (today vs yesterday)
            if len(hist) >= 2:
                prev_price = hist.iloc[-2]["Close"]
                price_change_pct = ((current_price - prev_price) / prev_price) * 100
            else:
                price_change_pct = 0.0
            
            # Calculate 30-day average volume
            avg_volume = hist["Volume"].mean()
            volume_change_pct = ((current_volume - avg_volume) / avg_volume) * 100 if avg_volume > 0 else 0.0
            
            # Validate data
            if not validate_price(current_price):
                logger.warning("Invalid price", ticker=ticker, price=current_price)
                return None
            
            if not validate_percentage(price_change_pct):
                logger.warning("Suspicious price change", ticker=ticker, change=price_change_pct)
                # Don't reject, just log warning
            
            # Extract other info
            market_cap = info.get("marketCap")
            pe_ratio = info.get("trailingPE") or info.get("forwardPE")
            
            # Get next earnings date if available
            next_earnings = None
            try:
                if hasattr(stock, 'get_earnings_dates'):
                    earnings_dates = stock.get_earnings_dates(limit=4)
                    if earnings_dates is not None and not earnings_dates.empty:
                        # Fix datetime comparison issue
                        from pandas import Timestamp
                        now = Timestamp.now(tz='America/New_York')
                        future_earnings = earnings_dates[earnings_dates.index > now]
                        if not future_earnings.empty:
                            next_earnings = future_earnings.index[0].to_pydatetime()
            except Exception as e:
                # Earnings date fetching is optional, don't fail the whole fetch
                logger.debug("Could not fetch earnings date", ticker=ticker, error=str(e))
            
            return StockData(
                ticker=ticker,
                price=float(current_price),
                price_change_pct=float(price_change_pct),
                volume=int(current_volume),
                volume_change_pct=float(volume_change_pct),
                market_cap=float(market_cap) if market_cap else None,
                pe_ratio=float(pe_ratio) if pe_ratio else None,
                next_earnings_date=next_earnings,
                is_trading_halted=False,  # yfinance doesn't provide this
                data_timestamp=datetime.utcnow(),
                data_source="yfinance"
            )
            
        except Exception as e:
            logger.error("yfinance sync fetch error", ticker=ticker, error=str(e))
            return None
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def _fetch_fmp(self, ticker: str) -> Optional[StockData]:
        """Fetch data using Financial Modeling Prep API"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        try:
            # Get quote data
            quote_url = f"{self.fmp_base_url}/quote/{ticker}"
            params = {"apikey": self.fmp_api_key}
            
            async with self.session.get(
                quote_url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                response.raise_for_status()
                quotes = await response.json()
                
                if not quotes or len(quotes) == 0:
                    logger.warning("No quote data from FMP", ticker=ticker)
                    return None
                
                quote = quotes[0]
                
                price = quote.get("price")
                change_pct = quote.get("changesPercentage")
                volume = quote.get("volume")
                avg_volume = quote.get("avgVolume")
                market_cap = quote.get("marketCap")
                pe = quote.get("pe")
                
                if price is None or change_pct is None:
                    return None
                
                # Calculate volume change %
                volume_change_pct = 0.0
                if volume and avg_volume and avg_volume > 0:
                    volume_change_pct = ((volume - avg_volume) / avg_volume) * 100
                
                return StockData(
                    ticker=ticker,
                    price=float(price),
                    price_change_pct=float(change_pct),
                    volume=int(volume) if volume else 0,
                    volume_change_pct=float(volume_change_pct),
                    market_cap=float(market_cap) if market_cap else None,
                    pe_ratio=float(pe) if pe else None,
                    next_earnings_date=None,  # Would need separate API call
                    is_trading_halted=False,
                    data_timestamp=datetime.utcnow(),
                    data_source="fmp"
                )
                
        except aiohttp.ClientError as e:
            logger.error("FMP fetch failed", ticker=ticker, error=str(e))
            return None
    
    async def fetch_multiple_stocks(
        self,
        tickers: List[str],
        use_cache: bool = True
    ) -> Dict[str, Optional[StockData]]:
        """
        Fetch data for multiple tickers concurrently.
        
        Args:
            tickers: List of ticker symbols
            use_cache: Whether to use cached data
            
        Returns:
            Dictionary mapping ticker to StockData
        """
        logger.info("Fetching multiple stocks", count=len(tickers))
        
        tasks = [
            self.fetch_stock_data(ticker, use_cache=use_cache)
            for ticker in tickers
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        stock_data_map = {}
        for ticker, result in zip(tickers, results):
            if isinstance(result, Exception):
                logger.error("Failed to fetch ticker", ticker=ticker, error=str(result))
                stock_data_map[ticker] = None
            else:
                stock_data_map[ticker] = result
        
        successful = sum(1 for v in stock_data_map.values() if v is not None)
        logger.info("Bulk fetch completed", total=len(tickers), successful=successful)
        
        return stock_data_map
    
    async def get_sector_etf_data(self, sector_etf: str) -> Optional[StockData]:
        """Fetch data for sector ETF"""
        return await self.fetch_stock_data(sector_etf)
    
    async def is_market_open(self) -> bool:
        """
        Check if US stock market is currently open.
        Simplified check based on time (NYSE hours: 9:30 AM - 4:00 PM ET, Mon-Fri)
        """
        from pytz import timezone
        
        et = timezone('US/Eastern')
        now_et = datetime.now(et)
        
        # Check if weekend
        if now_et.weekday() >= 5:  # Saturday=5, Sunday=6
            return False
        
        # Check market hours
        market_open = now_et.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = now_et.replace(hour=16, minute=0, second=0, microsecond=0)
        
        return market_open <= now_et <= market_close
    
    async def get_market_holidays(self) -> List[datetime]:
        """
        Get list of NYSE market holidays.
        Simplified - would need a proper calendar in production.
        """
        # TODO: Integrate with market calendar API or library
        # For now, return empty list
        return []
    
    def clear_cache(self):
        """Clear all cached data"""
        self.cache.clear()
        logger.info("Market data cache cleared")
    
    async def close(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None


# Global instance
_market_data_service: Optional[MarketDataService] = None


def get_market_data_service() -> MarketDataService:
    """Get or create global market data service instance"""
    global _market_data_service
    
    if _market_data_service is None:
        _market_data_service = MarketDataService()
    
    return _market_data_service


async def close_market_data_service():
    """Close global market data service"""
    global _market_data_service
    
    if _market_data_service:
        await _market_data_service.close()
        _market_data_service = None

