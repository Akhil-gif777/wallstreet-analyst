"""
Data Enrichment Service
Enriches insights with additional data (company names, prices, etc.)
"""

import yfinance as yf
import pandas as pd
from typing import Dict, Optional, List, Any
from datetime import datetime, timedelta
import structlog
from functools import lru_cache

logger = structlog.get_logger()

# Company name cache (to avoid repeated API calls)
_company_name_cache: Dict[str, str] = {}


@lru_cache(maxsize=500)
def get_company_name(ticker: str) -> Optional[str]:
    """
    Get company name for a ticker.
    Uses cache to avoid repeated lookups.
    """
    global _company_name_cache
    
    # Check cache first
    if ticker in _company_name_cache:
        return _company_name_cache[ticker]
    
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Try multiple fields for company name
        company_name = (
            info.get('longName') or 
            info.get('shortName') or 
            info.get('name') or
            ticker
        )
        
        _company_name_cache[ticker] = company_name
        return company_name
        
    except Exception as e:
        logger.warning(f"Failed to fetch company name for {ticker}", error=str(e))
        return ticker  # Fallback to ticker


def get_current_price_data(ticker: str) -> Dict[str, Any]:
    """
    Get current price data for a ticker.
    Returns: price, change, changePercent, volume, marketCap
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period="2d")
        
        if len(hist) < 1:
            return {}
        
        current_price = hist['Close'].iloc[-1]
        
        # Calculate change if we have 2 days of data
        if len(hist) >= 2:
            prev_close = hist['Close'].iloc[-2]
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100
        else:
            change = 0
            change_percent = 0
        
        return {
            "current_price": float(current_price),
            "price_change": float(change),
            "price_change_percent": float(change_percent),
            "volume": int(hist['Volume'].iloc[-1]) if len(hist) > 0 else None,
            "market_cap": info.get('marketCap')
        }
        
    except Exception as e:
        logger.warning(f"Failed to fetch price data for {ticker}", error=str(e))
        return {}


def get_historical_data(ticker: str, days: int = 7) -> List[Dict[str, Any]]:
    """
    Get historical price data for charting.
    Returns list of {date, price, volume}
    """
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=f"{days}d")
        
        data = []
        for date, row in hist.iterrows():
            data.append({
                "date": date.strftime("%b %d"),
                "price": float(row['Close']),
                "volume": int(row['Volume'])
            })
        
        return data
        
    except Exception as e:
        logger.warning(f"Failed to fetch historical data for {ticker}", error=str(e))
        return []


def calculate_correlation(ticker1: str, ticker2: str, days: int = 30) -> Optional[float]:
    """
    Calculate price correlation between two tickers.
    """
    try:
        stock1 = yf.Ticker(ticker1)
        stock2 = yf.Ticker(ticker2)
        
        hist1 = stock1.history(period=f"{days}d")
        hist2 = stock2.history(period=f"{days}d")
        
        if len(hist1) < 10 or len(hist2) < 10:
            return None
        
        # Align dates and calculate correlation
        combined = hist1[['Close']].join(hist2[['Close']], how='inner', rsuffix='_2')
        
        if len(combined) < 10:
            return None
        
        correlation = combined.iloc[:, 0].corr(combined.iloc[:, 1])
        
        return float(correlation) if not pd.isna(correlation) else None
        
    except Exception as e:
        logger.warning(f"Failed to calculate correlation between {ticker1} and {ticker2}", error=str(e))
        return None


def enrich_stock_insight(insight: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enrich stock insight with company name and price data.
    """
    ticker = insight.get('ticker')
    
    if not ticker:
        return insight
    
    # Add company name
    if not insight.get('company_name'):
        insight['company_name'] = get_company_name(ticker)
    
    # Add current price data
    price_data = get_current_price_data(ticker)
    insight.update(price_data)
    
    return insight


def get_sector_market_cap(tickers: List[str]) -> float:
    """
    Calculate total market cap for a list of tickers.
    """
    total = 0
    
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            market_cap = info.get('marketCap', 0)
            if market_cap:
                total += market_cap
        except Exception as e:
            logger.warning(f"Failed to fetch market cap for {ticker}", error=str(e))
            continue
    
    return total


# Preload common company names
COMMON_COMPANIES = {
    'AAPL': 'Apple Inc',
    'MSFT': 'Microsoft Corporation',
    'GOOGL': 'Alphabet Inc',
    'AMZN': 'Amazon.com Inc',
    'NVDA': 'NVIDIA Corporation',
    'TSLA': 'Tesla Inc',
    'META': 'Meta Platforms Inc',
    'AMD': 'Advanced Micro Devices',
    'INTC': 'Intel Corporation',
    'JPM': 'JPMorgan Chase & Co',
    'BAC': 'Bank of America Corporation',
    'GS': 'Goldman Sachs Group Inc',
    'MS': 'Morgan Stanley',
    'V': 'Visa Inc',
    'MA': 'Mastercard Incorporated',
    'PFE': 'Pfizer Inc',
    'JNJ': 'Johnson & Johnson',
    'UNH': 'UnitedHealth Group',
    'MRNA': 'Moderna Inc',
    'BA': 'Boeing Company',
    'GE': 'General Electric Company',
    'XOM': 'Exxon Mobil Corporation',
    'CVX': 'Chevron Corporation',
}

# Initialize cache with common names
_company_name_cache.update(COMMON_COMPANIES)

