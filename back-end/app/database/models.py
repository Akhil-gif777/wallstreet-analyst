"""Pydantic models for MongoDB collections and agent outputs"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(str):
    """Custom ObjectId type for Pydantic models"""
    
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return str(v)


# ============================================================================
# AGENT 1: NEWS FETCHER OUTPUT
# ============================================================================

class Article(BaseModel):
    """Raw news article from any source"""
    
    id: Optional[str] = Field(default=None, description="MongoDB ObjectId as string")
    title: str = Field(..., description="Article headline")
    content: str = Field(..., description="Full article text")
    source: Literal["newsapi", "fmp", "reddit", "yfinance", "rss", "finnhub", "alpha_vantage"] = Field(
        ..., description="Data source identifier"
    )
    url: Optional[str] = Field(default=None, description="Article URL")
    published_at: datetime = Field(..., description="Publication timestamp")
    fetched_at: datetime = Field(
        default_factory=datetime.utcnow, description="Fetch timestamp"
    )
    content_hash: str = Field(..., description="SHA256 hash for deduplication")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Source-specific metadata"
    )
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_schema_extra = {
            "example": {
                "title": "NVIDIA Reports Record Q4 Earnings",
                "content": "NVIDIA Corporation announced record quarterly revenue...",
                "source": "newsapi",
                "url": "https://example.com/nvda-earnings",
                "published_at": "2024-01-15T14:30:00Z",
                "content_hash": "a3b5c7...",
                "metadata": {"author": "Jane Smith", "category": "technology"}
            }
        }


# ============================================================================
# AGENT 2: ENTITY EXTRACTOR OUTPUT
# ============================================================================

class ExtractedEntities(BaseModel):
    """Entities extracted from article using LLM"""
    
    id: Optional[str] = Field(default=None, description="MongoDB ObjectId")
    article_id: str = Field(..., description="Reference to source article")
    tickers: List[str] = Field(
        default_factory=list, description="Extracted stock tickers (e.g., ['NVDA', 'AMD'])"
    )
    sectors: List[str] = Field(
        default_factory=list, description="Mentioned sectors (e.g., ['Technology', 'Semiconductors'])"
    )
    themes: List[str] = Field(
        default_factory=list, description="Key themes (e.g., ['AI infrastructure', 'GPU demand'])"
    )
    catalyst_type: Literal["earnings", "merger", "policy", "product", "macro", "other"] = Field(
        ..., description="Type of market catalyst"
    )
    extraction_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="LLM confidence in extraction"
    )
    raw_llm_response: str = Field(..., description="Raw LLM output for debugging")
    extracted_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "article_id": "507f1f77bcf86cd799439011",
                "tickers": ["NVDA", "AMD"],
                "sectors": ["Technology", "Semiconductors"],
                "themes": ["AI infrastructure boom", "GPU demand surge"],
                "catalyst_type": "earnings",
                "extraction_confidence": 0.92
            }
        }


# ============================================================================
# AGENT 3: SECTOR CLASSIFIER OUTPUT
# ============================================================================

class SectorClassification(BaseModel):
    """Validated sector classification for ticker"""
    
    ticker: str = Field(..., description="Stock ticker symbol")
    primary_sector: str = Field(..., description="GICS Level 1 sector")
    secondary_sectors: List[str] = Field(
        default_factory=list, description="Additional sectors for conglomerates"
    )
    industry_group: str = Field(..., description="GICS Level 2 industry group")
    classification_method: Literal["gics_lookup", "llm_inference", "hybrid"] = Field(
        ..., description="How sector was determined"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Classification confidence")
    is_multi_sector: bool = Field(default=False, description="True if conglomerate")
    classified_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "NVDA",
                "primary_sector": "Information Technology",
                "secondary_sectors": [],
                "industry_group": "Semiconductors & Semiconductor Equipment",
                "classification_method": "gics_lookup",
                "confidence": 1.0,
                "is_multi_sector": False
            }
        }


# ============================================================================
# AGENT 4: SECTOR MAPPER OUTPUT
# ============================================================================

class SectorMapping(BaseModel):
    """Mapping of sector to related tickers"""
    
    sector: str = Field(..., description="Sector name")
    related_tickers: List[str] = Field(..., description="All related stock tickers")
    ticker_relationships: Dict[str, str] = Field(
        ..., description="Relationship type per ticker (leader/peer/supplier)"
    )
    sector_etf: Optional[str] = Field(
        default=None, description="Sector ETF ticker (e.g., XLK for Technology)"
    )
    market_cap_coverage: float = Field(
        ..., ge=0.0, le=1.0, description="% of sector market cap covered"
    )
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "sector": "Semiconductors",
                "related_tickers": ["NVDA", "AMD", "TSM", "INTC"],
                "ticker_relationships": {
                    "NVDA": "leader",
                    "AMD": "peer",
                    "TSM": "supplier",
                    "INTC": "peer"
                },
                "sector_etf": "XLK",
                "market_cap_coverage": 0.75
            }
        }


# ============================================================================
# AGENT 5: STOCK DATA OUTPUT
# ============================================================================

class StockData(BaseModel):
    """Market data for individual stock"""
    
    ticker: str = Field(..., description="Stock ticker symbol")
    price: float = Field(..., description="Current/latest price")
    price_change_pct: float = Field(..., description="Today's price change %")
    volume: int = Field(..., description="Trading volume")
    volume_change_pct: float = Field(..., description="Volume change vs 30-day avg %")
    market_cap: Optional[float] = Field(default=None, description="Market capitalization")
    pe_ratio: Optional[float] = Field(default=None, description="Price-to-earnings ratio")
    next_earnings_date: Optional[datetime] = Field(
        default=None, description="Upcoming earnings date"
    )
    is_trading_halted: bool = Field(default=False, description="Trading halt status")
    data_timestamp: datetime = Field(..., description="When data was fetched")
    data_source: Literal["yfinance", "fmp", "finnhub"] = Field(
        ..., description="Data provider"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "NVDA",
                "price": 875.50,
                "price_change_pct": 3.4,
                "volume": 52000000,
                "volume_change_pct": 45.2,
                "market_cap": 2150000000000,
                "pe_ratio": 68.5,
                "is_trading_halted": False,
                "data_source": "yfinance"
            }
        }


# ============================================================================
# AGENT 6: STOCK ANALYST OUTPUT (MICRO)
# ============================================================================

class StockInsight(BaseModel):
    """Stock-level analysis with reasoning"""
    
    id: Optional[str] = Field(default=None, description="MongoDB ObjectId")
    ticker: str = Field(..., description="Stock ticker")
    sector: str = Field(..., description="Stock's sector")
    catalyst: str = Field(..., description="Brief catalyst description")
    reasoning: str = Field(..., description="LLM-generated detailed explanation")
    sentiment: float = Field(
        ..., ge=-1.0, le=1.0, description="Sentiment score: -1 (bearish) to +1 (bullish)"
    )
    micro_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence in this analysis"
    )
    price_impact_estimate: Literal[
        "strong_positive", "moderate_positive", "neutral", "moderate_negative", "strong_negative"
    ] = Field(..., description="Expected price impact")
    related_stocks: List[str] = Field(
        default_factory=list, description="Tickers affected by spillover"
    )
    supporting_articles: List[str] = Field(
        default_factory=list, description="Article IDs supporting this insight"
    )
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "NVDA",
                "sector": "Technology",
                "catalyst": "Record GPU demand from AI infrastructure spending",
                "reasoning": "NVIDIA's Q4 earnings beat expectations with 265% YoY revenue growth...",
                "sentiment": 0.88,
                "micro_confidence": 0.93,
                "price_impact_estimate": "strong_positive",
                "related_stocks": ["AMD", "TSM"]
            }
        }


# ============================================================================
# AGENT 7: SECTOR ANALYST OUTPUT (MACRO)
# ============================================================================

class SectorInsight(BaseModel):
    """Sector-level aggregated analysis"""
    
    id: Optional[str] = Field(default=None, description="MongoDB ObjectId")
    sector: str = Field(..., description="Sector name")
    avg_sentiment: float = Field(
        ..., ge=-1.0, le=1.0, description="Market-cap weighted average sentiment"
    )
    macro_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence in sector analysis"
    )
    key_drivers: List[str] = Field(
        ..., description="Main factors affecting sector (e.g., ['AI demand', 'Earnings beats'])"
    )
    top_stocks: List[Dict[str, Any]] = Field(
        ..., description="Top contributing stocks with their contribution %"
    )
    etf_correlation: Optional[float] = Field(
        default=None, ge=-1.0, le=1.0, description="Correlation with sector ETF"
    )
    market_cap_weighted_return: float = Field(
        ..., description="Aggregate sector return weighted by market cap"
    )
    divergence_detected: bool = Field(
        default=False, description="True if mixed signals within sector"
    )
    sector_outlook: Literal["bullish", "neutral", "bearish"] = Field(
        ..., description="Overall sector outlook"
    )
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "sector": "Technology",
                "avg_sentiment": 0.88,
                "macro_confidence": 0.91,
                "key_drivers": ["AI infrastructure boom", "Cloud CapEx increase"],
                "top_stocks": [
                    {"ticker": "NVDA", "contribution": 0.35},
                    {"ticker": "AMD", "contribution": 0.18}
                ],
                "etf_correlation": 0.87,
                "market_cap_weighted_return": 4.2,
                "divergence_detected": False,
                "sector_outlook": "bullish"
            }
        }


# ============================================================================
# AGENT 8: MARKET FUSION OUTPUT
# ============================================================================

class MarketNarrative(BaseModel):
    """Market-wide narrative synthesized from all sectors"""
    
    market_regime: Literal["risk_on", "risk_off", "rotation", "mixed", "uncertain"] = Field(
        ..., description="Current market regime"
    )
    dominant_themes: List[str] = Field(
        ..., description="Top market themes (e.g., ['AI infrastructure', 'Rate cuts'])"
    )
    sector_rankings: List[Dict[str, Any]] = Field(
        ..., description="Sectors ranked by strength with sentiment scores"
    )
    cross_sector_correlations: Dict[str, float] = Field(
        default_factory=dict, description="Correlation between sectors (e.g., Tech-Energy: -0.3)"
    )
    narrative_summary: str = Field(
        ..., description="2-3 paragraph LLM-generated market story"
    )
    market_breadth: float = Field(
        ..., ge=0.0, le=1.0, description="% of sectors with positive sentiment"
    )
    fusion_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "market_regime": "risk_on",
                "dominant_themes": ["AI infrastructure boom", "Fed rate cut optimism"],
                "sector_rankings": [
                    {"sector": "Technology", "rank": 1, "sentiment": 0.88},
                    {"sector": "Financials", "rank": 2, "sentiment": 0.72}
                ],
                "narrative_summary": "Technology sector leads market rally as AI demand...",
                "market_breadth": 0.73
            }
        }


# ============================================================================
# AGENT 9: SENTIMENT SCORER OUTPUT
# ============================================================================

class ScoredInsight(BaseModel):
    """Insight with enhanced sentiment and confidence scores"""
    
    original_insight: Dict[str, Any] = Field(
        ..., description="Original StockInsight or SectorInsight as dict"
    )
    final_sentiment: float = Field(
        ..., ge=-1.0, le=1.0, description="Adjusted sentiment after scoring"
    )
    final_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Adjusted confidence after scoring"
    )
    score_breakdown: Dict[str, float] = Field(
        ..., description="Individual score components (source_weight, recency, etc.)"
    )
    source_quality_score: float = Field(
        ..., ge=0.0, le=1.0, description="Quality score of news sources"
    )
    cross_validation_boost: float = Field(
        default=1.0, ge=0.0, description="Boost if multiple sources agree"
    )
    scored_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "original_insight": {"ticker": "NVDA", "sentiment": 0.85},
                "final_sentiment": 0.88,
                "final_confidence": 0.93,
                "score_breakdown": {
                    "source_weight": 0.95,
                    "recency_decay": 1.0,
                    "cross_validation": 1.1
                },
                "source_quality_score": 0.95
            }
        }


# ============================================================================
# AGENT 10: INSIGHT AGGREGATOR OUTPUT
# ============================================================================

class AggregatedInsights(BaseModel):
    """Deduplicated and ranked insights by confidence tier"""
    
    high_confidence: List[ScoredInsight] = Field(
        default_factory=list, description="Insights with confidence >= 0.85"
    )
    emerging_themes: List[ScoredInsight] = Field(
        default_factory=list, description="Insights with 0.70 <= confidence < 0.85"
    )
    watchlist: List[ScoredInsight] = Field(
        default_factory=list, description="Insights with 0.60 <= confidence < 0.70"
    )
    total_insights_processed: int = Field(..., description="Total insights analyzed")
    duplicates_removed: int = Field(..., description="Number of duplicates filtered")
    conflicts_resolved: int = Field(..., description="Number of conflicts resolved")
    aggregation_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "high_confidence": [],
                "total_insights_processed": 145,
                "duplicates_removed": 23,
                "conflicts_resolved": 5
            }
        }


# ============================================================================
# AGENT 11: REPORT GENERATOR OUTPUT
# ============================================================================

class MarketReport(BaseModel):
    """Final comprehensive market report"""

    id: Optional[str] = Field(default=None, description="MongoDB ObjectId")
    report_id: str = Field(..., description="Unique report identifier")
    report_date: datetime = Field(..., description="Report generation date")
    run_id: Optional[str] = Field(default=None, description="Analysis run identifier (e.g., run_20250101_143052)")
    market_narrative: MarketNarrative = Field(..., description="Market-level narrative")
    sector_summary: List[SectorInsight] = Field(
        default_factory=list, description="All sector insights"
    )
    top_stock_insights: List[StockInsight] = Field(
        default_factory=list, description="Top 20 stock insights by score"
    )
    report_table: List[Dict[str, Any]] = Field(
        default_factory=list, description="Tabular format for display"
    )
    markdown_report: str = Field(..., description="Human-readable markdown report")
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Metadata (articles_processed, tickers_analyzed, etc.)"
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "report_id": "report_2024-01-15",
                "report_date": "2024-01-15T00:00:00Z",
                "metadata": {
                    "articles_processed": 287,
                    "tickers_analyzed": 145,
                    "sectors_covered": 11
                }
            }
        }


# ============================================================================
# HELPER MODELS
# ============================================================================

class AnalysisError(BaseModel):
    """Error tracking for failed analysis steps"""
    
    agent_name: str = Field(..., description="Agent that encountered error")
    error_type: str = Field(..., description="Type of error")
    error_message: str = Field(..., description="Detailed error message")
    input_data: Optional[Dict[str, Any]] = Field(
        default=None, description="Input that caused error"
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "agent_name": "EntityExtractor",
                "error_type": "LLMTimeout",
                "error_message": "Ollama request timed out after 300s"
            }
        }

