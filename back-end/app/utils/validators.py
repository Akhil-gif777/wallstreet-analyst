"""Validators for tickers, data quality, and input validation"""

import re
from typing import Optional, Tuple
from thefuzz import fuzz
import structlog

logger = structlog.get_logger()

# Common US stock exchanges
VALID_EXCHANGES = ["NASDAQ", "NYSE", "AMEX", "NYSEARCA"]

# Ticker validation regex: 1-5 uppercase letters
TICKER_PATTERN = re.compile(r'^[A-Z]{1,5}$')

# Known invalid/ambiguous ticker patterns
INVALID_TICKERS = {
    "A", "I",  # Too generic
    "CEO", "CFO", "AI", "ML",  # Abbreviations, not tickers
    "USA", "US", "UK",  # Countries
}

# Common ticker aliases and corrections
TICKER_ALIASES = {
    "GOOGL": "GOOGL",  # Preferred over GOOG
    "GOOG": "GOOGL",
    "BRK.A": "BRK-A",
    "BRK.B": "BRK-B",
    "META": "META",  # Formerly FB
    "FB": "META",
}


def normalize_ticker(ticker: str) -> str:
    """Normalize ticker symbol to standard format"""
    ticker = ticker.strip().upper()
    
    # Handle special characters
    ticker = ticker.replace(".", "-")
    
    # Apply aliases
    if ticker in TICKER_ALIASES:
        ticker = TICKER_ALIASES[ticker]
    
    return ticker


def is_valid_ticker(ticker: str) -> bool:
    """
    Basic validation of ticker format.
    Returns True if ticker matches expected pattern.
    """
    ticker = normalize_ticker(ticker)
    
    # Check pattern
    if not TICKER_PATTERN.match(ticker):
        return False
    
    # Check against invalid list
    if ticker in INVALID_TICKERS:
        return False
    
    return True


def validate_ticker(ticker: str, context: Optional[str] = None) -> Tuple[bool, Optional[str], float]:
    """
    Comprehensive ticker validation with context awareness.
    
    Args:
        ticker: Ticker symbol to validate
        context: Optional context text to help disambiguation
        
    Returns:
        Tuple of (is_valid, normalized_ticker, confidence)
    """
    if not ticker:
        return False, None, 0.0
    
    ticker = normalize_ticker(ticker)
    
    # Basic format check
    if not is_valid_ticker(ticker):
        logger.debug("Invalid ticker format", ticker=ticker)
        return False, None, 0.0
    
    # Context-based validation
    confidence = 0.5  # Base confidence
    
    if context:
        context_lower = context.lower()
        
        # Boost confidence if mentioned with company-related terms
        company_indicators = [
            "stock", "shares", "ticker", "trading", "nasdaq", "nyse",
            "earnings", "revenue", "price", "market cap"
        ]
        
        if any(indicator in context_lower for indicator in company_indicators):
            confidence += 0.3
        
        # Reduce confidence if appears in generic context
        generic_indicators = ["the", "a", "an", "is", "are"]
        if ticker.lower() in generic_indicators:
            confidence -= 0.4
    
    # Additional validation for single-letter tickers
    if len(ticker) == 1:
        confidence = max(0.0, confidence - 0.3)
    
    # Cap confidence
    confidence = min(1.0, max(0.0, confidence))
    
    # Minimum confidence threshold
    if confidence < 0.3:
        return False, None, confidence
    
    return True, ticker, confidence


def fuzzy_match_ticker(input_ticker: str, known_tickers: list, threshold: float = 0.85) -> Optional[str]:
    """
    Fuzzy match ticker against known tickers to handle typos/misspellings.
    
    Args:
        input_ticker: Potentially misspelled ticker
        known_tickers: List of valid tickers
        threshold: Similarity threshold (0.0 to 1.0)
        
    Returns:
        Best matching ticker or None if no good match
    """
    input_ticker = normalize_ticker(input_ticker)
    
    best_match = None
    best_score = 0.0
    
    for known_ticker in known_tickers:
        # Use token_sort_ratio for flexibility
        score = fuzz.ratio(input_ticker, known_ticker) / 100.0
        
        if score > best_score and score >= threshold:
            best_score = score
            best_match = known_ticker
    
    if best_match:
        logger.info(
            "Fuzzy matched ticker",
            input=input_ticker,
            match=best_match,
            score=best_score
        )
    
    return best_match


def extract_tickers_from_text(text: str) -> list:
    """
    Extract potential ticker symbols from text.
    Uses pattern matching and heuristics.
    """
    # Find all uppercase words that match ticker pattern
    potential_tickers = re.findall(r'\b[A-Z]{1,5}\b', text)
    
    validated_tickers = []
    for ticker in potential_tickers:
        # Get surrounding context (50 chars before and after)
        ticker_pos = text.find(ticker)
        context_start = max(0, ticker_pos - 50)
        context_end = min(len(text), ticker_pos + len(ticker) + 50)
        context = text[context_start:context_end]
        
        is_valid, normalized, confidence = validate_ticker(ticker, context)
        
        if is_valid and confidence >= 0.5:
            validated_tickers.append(normalized)
    
    # Remove duplicates while preserving order
    return list(dict.fromkeys(validated_tickers))


def validate_price(price: float) -> bool:
    """Validate stock price is within reasonable range"""
    if price is None:
        return False
    
    # Penny stocks to mega stocks
    if price < 0.01 or price > 1000000:
        return False
    
    return True


def validate_percentage(pct: float) -> bool:
    """Validate percentage change is within reasonable daily limits"""
    if pct is None:
        return False
    
    # Daily circuit breakers are typically ±20-30%
    # Allow wider range for extreme cases
    if abs(pct) > 100:
        return False
    
    return True


def is_penny_stock(price: float) -> bool:
    """Check if stock is a penny stock (< $5)"""
    return price is not None and price < 5.0


def sanitize_text(text: str) -> str:
    """Clean and sanitize text input"""
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove non-printable characters
    text = ''.join(char for char in text if char.isprintable() or char in '\n\t')
    
    # Trim
    text = text.strip()
    
    return text

