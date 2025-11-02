"""GICS sector taxonomy and mappings"""

from typing import Dict, List, Optional, Tuple

# GICS Level 1: 11 Major Sectors
GICS_SECTORS = {
    "Energy": {
        "industry_groups": ["Energy Equipment & Services", "Oil, Gas & Consumable Fuels"],
        "etf": "XLE",
        "keywords": ["oil", "gas", "energy", "petroleum", "drilling", "refining"]
    },
    "Materials": {
        "industry_groups": ["Chemicals", "Construction Materials", "Metals & Mining", "Paper & Forest Products"],
        "etf": "XLB",
        "keywords": ["mining", "metals", "chemicals", "steel", "copper", "materials"]
    },
    "Industrials": {
        "industry_groups": ["Aerospace & Defense", "Building Products", "Construction & Engineering", 
                           "Electrical Equipment", "Industrial Conglomerates", "Machinery", 
                           "Trading Companies & Distributors", "Airlines", "Transportation"],
        "etf": "XLI",
        "keywords": ["aerospace", "defense", "construction", "machinery", "transportation", "airline"]
    },
    "Consumer Discretionary": {
        "industry_groups": ["Automobiles", "Auto Components", "Household Durables", "Leisure Products",
                           "Textiles", "Hotels, Restaurants & Leisure", "Diversified Consumer Services",
                           "Distributors", "Internet & Direct Marketing Retail", "Specialty Retail"],
        "etf": "XLY",
        "keywords": ["retail", "automobile", "hotel", "restaurant", "entertainment", "consumer", "amazon"]
    },
    "Consumer Staples": {
        "industry_groups": ["Food & Staples Retailing", "Beverages", "Food Products", 
                           "Tobacco", "Household Products", "Personal Products"],
        "etf": "XLP",
        "keywords": ["food", "beverage", "grocery", "staples", "walmart", "costco"]
    },
    "Health Care": {
        "industry_groups": ["Health Care Equipment & Supplies", "Health Care Providers & Services",
                           "Health Care Technology", "Biotechnology", "Pharmaceuticals", "Life Sciences"],
        "etf": "XLV",
        "keywords": ["healthcare", "pharmaceutical", "biotech", "medical", "hospital", "drug"]
    },
    "Financials": {
        "industry_groups": ["Banks", "Thrifts & Mortgage Finance", "Diversified Financial Services",
                           "Consumer Finance", "Capital Markets", "Mortgage REITs", "Insurance"],
        "etf": "XLF",
        "keywords": ["bank", "insurance", "financial", "credit", "lending", "mortgage", "capital"]
    },
    "Information Technology": {
        "industry_groups": ["Software", "IT Services", "Communications Equipment", "Technology Hardware",
                           "Semiconductors & Semiconductor Equipment", "Electronic Equipment & Instruments"],
        "etf": "XLK",
        "keywords": ["technology", "software", "semiconductor", "chip", "computer", "ai", "cloud", "tech"]
    },
    "Communication Services": {
        "industry_groups": ["Diversified Telecommunication Services", "Wireless Telecommunication Services",
                           "Media", "Entertainment", "Interactive Media & Services"],
        "etf": "XLC",
        "keywords": ["telecom", "media", "entertainment", "wireless", "internet", "social media"]
    },
    "Utilities": {
        "industry_groups": ["Electric Utilities", "Gas Utilities", "Multi-Utilities", 
                           "Water Utilities", "Independent Power Producers"],
        "etf": "XLU",
        "keywords": ["utility", "electric", "power", "water", "renewable"]
    },
    "Real Estate": {
        "industry_groups": ["Equity REITs", "Real Estate Management & Development"],
        "etf": "XLRE",
        "keywords": ["real estate", "reit", "property", "housing", "commercial real estate"]
    }
}

# Common sub-sectors for more granular classification
SUB_SECTORS = {
    "Semiconductors": {
        "parent": "Information Technology",
        "tickers": ["NVDA", "AMD", "INTC", "TSM", "ASML", "QCOM", "AVGO", "TXN", "ADI", "MRVL"],
        "keywords": ["semiconductor", "chip", "gpu", "cpu", "processor"]
    },
    "Cloud Computing": {
        "parent": "Information Technology",
        "tickers": ["MSFT", "AMZN", "GOOGL", "CRM", "ORCL", "IBM"],
        "keywords": ["cloud", "saas", "platform", "infrastructure"]
    },
    "AI & Machine Learning": {
        "parent": "Information Technology",
        "tickers": ["NVDA", "MSFT", "GOOGL", "META", "AMZN"],
        "keywords": ["ai", "artificial intelligence", "machine learning", "generative ai", "llm"]
    },
    "E-Commerce": {
        "parent": "Consumer Discretionary",
        "tickers": ["AMZN", "SHOP", "EBAY", "ETSY"],
        "keywords": ["ecommerce", "e-commerce", "online retail", "marketplace"]
    },
    "Electric Vehicles": {
        "parent": "Consumer Discretionary",
        "tickers": ["TSLA", "RIVN", "LCID", "NIO", "F", "GM"],
        "keywords": ["electric vehicle", "ev", "battery", "tesla"]
    },
    "Renewable Energy": {
        "parent": "Utilities",
        "tickers": ["ENPH", "SEDG", "RUN", "NEE"],
        "keywords": ["solar", "wind", "renewable", "clean energy"]
    },
    "Biotechnology": {
        "parent": "Health Care",
        "tickers": ["MRNA", "GILD", "AMGN", "VRTX", "REGN"],
        "keywords": ["biotech", "gene therapy", "mrna", "biologics"]
    },
    "Cryptocurrency": {
        "parent": "Financials",
        "tickers": ["COIN", "MSTR", "SQ"],
        "keywords": ["crypto", "bitcoin", "blockchain", "cryptocurrency"]
    }
}


def get_sector_etf(sector: str) -> Optional[str]:
    """Get sector ETF ticker for a given sector"""
    sector_data = GICS_SECTORS.get(sector)
    if sector_data:
        return sector_data.get("etf")
    
    # Check sub-sectors
    for subsector_data in SUB_SECTORS.values():
        if subsector_data["parent"] == sector:
            parent_sector = GICS_SECTORS.get(subsector_data["parent"])
            if parent_sector:
                return parent_sector.get("etf")
    
    return None


def validate_sector(sector: str) -> Tuple[bool, Optional[str]]:
    """
    Validate if sector exists in GICS taxonomy.
    Returns (is_valid, normalized_sector_name)
    """
    # Check exact match (case insensitive)
    for gics_sector in GICS_SECTORS.keys():
        if sector.lower() == gics_sector.lower():
            return True, gics_sector
    
    # Check if it's a sub-sector
    for subsector_name, subsector_data in SUB_SECTORS.items():
        if sector.lower() == subsector_name.lower():
            return True, subsector_data["parent"]
    
    # Check keywords
    sector_lower = sector.lower()
    for gics_sector, sector_data in GICS_SECTORS.items():
        if any(keyword in sector_lower for keyword in sector_data["keywords"]):
            return True, gics_sector
    
    return False, None


def find_sector_by_keywords(text: str) -> List[str]:
    """Find potential sectors mentioned in text based on keywords"""
    text_lower = text.lower()
    found_sectors = set()
    
    for sector, sector_data in GICS_SECTORS.items():
        if any(keyword in text_lower for keyword in sector_data["keywords"]):
            found_sectors.add(sector)
    
    return list(found_sectors)


def get_subsector_tickers(subsector: str) -> List[str]:
    """Get known tickers for a sub-sector"""
    subsector_data = SUB_SECTORS.get(subsector)
    if subsector_data:
        return subsector_data.get("tickers", [])
    return []


def classify_ticker_sector(ticker: str) -> Optional[str]:
    """
    Classify ticker into sector based on known mappings.
    This is a fallback for common tickers.
    """
    # Check all sub-sectors first for more specific classification
    for subsector_name, subsector_data in SUB_SECTORS.items():
        if ticker in subsector_data["tickers"]:
            return subsector_data["parent"]
    
    # Fallback to common ticker mappings
    ticker_sector_map = {
        # Technology
        "AAPL": "Information Technology", "MSFT": "Information Technology",
        "GOOGL": "Communication Services", "META": "Communication Services",
        
        # Financials
        "JPM": "Financials", "BAC": "Financials", "GS": "Financials", "MS": "Financials",
        
        # Energy
        "XOM": "Energy", "CVX": "Energy", "COP": "Energy",
        
        # Healthcare
        "JNJ": "Health Care", "UNH": "Health Care", "PFE": "Health Care",
        
        # Consumer
        "WMT": "Consumer Staples", "PG": "Consumer Staples",
        "HD": "Consumer Discretionary", "MCD": "Consumer Discretionary",
    }
    
    return ticker_sector_map.get(ticker)


def get_all_sectors() -> List[str]:
    """Get list of all GICS Level 1 sectors"""
    return list(GICS_SECTORS.keys())


def get_industry_groups(sector: str) -> List[str]:
    """Get industry groups for a sector"""
    sector_data = GICS_SECTORS.get(sector)
    if sector_data:
        return sector_data.get("industry_groups", [])
    return []

