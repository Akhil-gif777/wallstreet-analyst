"""
API Response Models - Frontend-Compatible Format

These models transform internal database models to the format expected by the frontend.
"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


# ============================================================================
# Frontend-Compatible Response Models
# ============================================================================

class SectorRankingResponse(BaseModel):
    """Sector ranking for frontend display"""
    rank: int
    sector: str
    sentiment: float  # 0-1 scale
    aggregate_score: float
    stock_count: int
    trend: Optional[Literal['up', 'down', 'neutral']] = None
    trend_value: Optional[float] = None


class StockInsightResponse(BaseModel):
    """Stock insight for frontend display"""
    ticker: str
    company_name: Optional[str] = None
    sector: str
    catalyst: str
    reasoning: str
    sentiment: float  # 0-1 scale
    confidence: float  # 0-1 scale
    final_confidence: Optional[float] = None
    tier: Literal['high_confidence', 'emerging', 'watchlist']  # Confidence tier
    price_impact: Literal['strong_positive', 'positive', 'neutral', 'negative', 'strong_negative']
    analysis_timestamp: Optional[str] = None
    sources: Optional[List[str]] = None
    article_count: Optional[int] = None
    # Optional market data fields
    current_price: Optional[float] = None
    price_change: Optional[float] = None
    price_change_percent: Optional[float] = None
    volume: Optional[int] = None
    market_cap: Optional[float] = None


class ReportMetadataResponse(BaseModel):
    """Report metadata"""
    articles_processed: int
    total_insights: int
    analysis_duration_seconds: Optional[int] = None
    high_confidence_count: Optional[int] = None
    sectors_analyzed: Optional[int] = None


class TierStatsResponse(BaseModel):
    """Confidence tier statistics"""
    high_confidence: int = 0
    emerging: int = 0
    watchlist: int = 0
    avg_confidence: float = 0.0


class MarketReportResponse(BaseModel):
    """
    Flattened market report response for frontend.
    This is what the frontend expects!
    """
    _id: str
    report_id: str
    report_date: str  # ISO format
    run_id: Optional[str]  # Analysis run identifier
    market_regime: Literal['risk_on', 'risk_off', 'rotation', 'mixed', 'uncertain']
    market_breadth: float  # 0-1 scale
    dominant_themes: List[str]
    sector_rankings: List[SectorRankingResponse]
    top_stock_insights: List[StockInsightResponse]
    tier_stats: TierStatsResponse
    metadata: ReportMetadataResponse


class SectorInsightResponse(BaseModel):
    """Sector insight for frontend display"""
    sector: str
    sentiment: float  # 0-1 scale (aggregated)
    aggregate_confidence: float
    stocks_analyzed: int
    key_drivers: List[str]
    top_stocks: List[str]
    market_cap_weighted_sentiment: float
    analysis_timestamp: str
    risk_factors: Optional[List[str]] = None
    opportunities: Optional[List[str]] = None


# ============================================================================
# Transformation Functions
# ============================================================================

def transform_stock_insight_to_response(insight: Dict[str, Any], report_date: Optional[datetime] = None) -> StockInsightResponse:
    """
    Transform internal StockInsight to frontend-compatible format.

    Handles:
    - field name mapping (micro_confidence -> confidence)
    - price_impact value normalization
    - datetime to ISO string conversion

    Args:
        insight: Stock insight dictionary
        report_date: Optional report generation date to use as timestamp (for consistency)
    """
    # Map price impact values
    price_impact_map = {
        'strong_positive': 'strong_positive',
        'moderate_positive': 'positive',
        'positive': 'positive',
        'neutral': 'neutral',
        'moderate_negative': 'negative',
        'negative': 'negative',
        'strong_negative': 'strong_negative'
    }
    
    raw_price_impact = insight.get('price_impact_estimate', insight.get('price_impact', 'neutral'))
    price_impact = price_impact_map.get(raw_price_impact, 'neutral')
    
    # Get confidence (could be micro_confidence or confidence)
    confidence = insight.get('micro_confidence', insight.get('confidence', 0.5))
    final_confidence = insight.get('final_confidence')

    # Calculate tier based on final_confidence (or confidence if not available)
    tier_confidence = final_confidence if final_confidence is not None else confidence
    if tier_confidence >= 0.85:
        tier = 'high_confidence'
    elif tier_confidence >= 0.70:
        tier = 'emerging'
    else:
        tier = 'watchlist'

    # Convert timestamp - use report_date if provided for consistency
    if report_date:
        # Use the report generation date for all insights (shows when report was created)
        timestamp = report_date.isoformat() if isinstance(report_date, datetime) else report_date
    else:
        # Fallback to individual insight timestamp
        timestamp = insight.get('analysis_timestamp')
        if timestamp and isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat()
        elif isinstance(timestamp, str):
            pass  # Already a string
        else:
            timestamp = None

    return StockInsightResponse(
        ticker=insight.get('ticker', ''),
        company_name=insight.get('company_name'),
        sector=insight.get('sector', ''),
        catalyst=insight.get('catalyst', ''),
        reasoning=insight.get('reasoning', ''),
        sentiment=insight.get('sentiment', 0.5),
        confidence=confidence,
        final_confidence=final_confidence,
        tier=tier,
        price_impact=price_impact,
        analysis_timestamp=timestamp,
        sources=insight.get('sources'),
        article_count=insight.get('article_count'),
        current_price=insight.get('current_price'),
        price_change=insight.get('price_change'),
        price_change_percent=insight.get('price_change_percent'),
        volume=insight.get('volume'),
        market_cap=insight.get('market_cap')
    )


def transform_sector_ranking(ranking: Dict[str, Any], rank: int) -> SectorRankingResponse:
    """Transform sector ranking to frontend format"""
    sentiment = ranking.get('sentiment', 0.5)
    
    # Determine trend based on sentiment
    if sentiment > 0.6:
        trend = 'up'
        trend_value = (sentiment - 0.5) * 100  # Convert to percentage change
    elif sentiment < 0.4:
        trend = 'down'
        trend_value = (sentiment - 0.5) * 100
    else:
        trend = 'neutral'
        trend_value = 0.0
    
    return SectorRankingResponse(
        rank=rank,
        sector=ranking.get('sector', ''),
        sentiment=sentiment,
        aggregate_score=ranking.get('aggregate_score', sentiment),
        stock_count=ranking.get('stock_count', 0),
        trend=trend,
        trend_value=trend_value
    )


def transform_market_report_to_response(report: Dict[str, Any]) -> MarketReportResponse:
    """
    Transform internal MarketReport (nested structure) to frontend format (flat structure).
    
    This is the key transformation that makes the backend compatible with the frontend!
    """
    # Extract nested market_narrative
    market_narrative = report.get('market_narrative', {})
    
    # Convert report_date to ISO string
    report_date = report.get('report_date')
    if isinstance(report_date, datetime):
        report_date = report_date.isoformat()
    elif not isinstance(report_date, str):
        report_date = datetime.utcnow().isoformat()
    
    # Transform sector rankings
    sector_rankings = []
    for idx, ranking in enumerate(market_narrative.get('sector_rankings', []), start=1):
        sector_rankings.append(transform_sector_ranking(ranking, idx))
    
    # Transform stock insights - pass report_date for consistent timestamps
    top_stock_insights = []
    report_date_obj = report.get('report_date')
    if isinstance(report_date_obj, str):
        try:
            report_date_obj = datetime.fromisoformat(report_date_obj)
        except:
            report_date_obj = None

    for insight in report.get('top_stock_insights', []):
        top_stock_insights.append(transform_stock_insight_to_response(insight, report_date=report_date_obj))

    # Calculate tier statistics from transformed insights
    tier_counts = {'high_confidence': 0, 'emerging': 0, 'watchlist': 0}
    total_confidence = 0.0

    for insight in top_stock_insights:
        tier_counts[insight.tier] += 1
        # Use final_confidence if available, otherwise confidence
        confidence_val = insight.final_confidence if insight.final_confidence is not None else insight.confidence
        total_confidence += confidence_val

    avg_confidence = total_confidence / len(top_stock_insights) if top_stock_insights else 0.0

    tier_stats = TierStatsResponse(
        high_confidence=tier_counts['high_confidence'],
        emerging=tier_counts['emerging'],
        watchlist=tier_counts['watchlist'],
        avg_confidence=avg_confidence
    )

    # Build metadata
    raw_metadata = report.get('metadata', {})
    metadata = ReportMetadataResponse(
        articles_processed=raw_metadata.get('articles_fetched', raw_metadata.get('articles_processed', 0)),
        total_insights=raw_metadata.get('total_insights', len(top_stock_insights)),
        analysis_duration_seconds=raw_metadata.get('analysis_duration_seconds'),
        high_confidence_count=raw_metadata.get('high_confidence_insights'),
        sectors_analyzed=raw_metadata.get('sectors_mapped', raw_metadata.get('sectors_analyzed'))
    )

    # Flatten the structure
    return MarketReportResponse(
        _id=str(report.get('_id', '')),
        report_id=report.get('report_id', ''),
        report_date=report_date,
        run_id=report.get('run_id'),  # Include run_id from report
        market_regime=market_narrative.get('market_regime', 'uncertain'),
        market_breadth=market_narrative.get('market_breadth', 0.5),
        dominant_themes=market_narrative.get('dominant_themes', []),
        sector_rankings=sector_rankings,
        top_stock_insights=top_stock_insights,
        tier_stats=tier_stats,
        metadata=metadata
    )


def transform_sector_insight_to_response(insight: Dict[str, Any]) -> SectorInsightResponse:
    """Transform internal SectorInsight to frontend format"""
    # Convert timestamp
    timestamp = insight.get('analysis_timestamp')
    if isinstance(timestamp, datetime):
        timestamp = timestamp.isoformat()
    elif not isinstance(timestamp, str):
        timestamp = datetime.utcnow().isoformat()
    
    # Extract top stocks (could be list of dicts or list of strings)
    top_stocks_raw = insight.get('top_stocks', [])
    if top_stocks_raw and isinstance(top_stocks_raw[0], dict):
        # List of dicts like [{"ticker": "NVDA", "contribution": 0.35}]
        top_stocks = [stock.get('ticker', '') for stock in top_stocks_raw]
    else:
        # Already list of strings
        top_stocks = top_stocks_raw
    
    return SectorInsightResponse(
        sector=insight.get('sector', ''),
        sentiment=insight.get('avg_sentiment', insight.get('sentiment', 0.5)),
        aggregate_confidence=insight.get('macro_confidence', insight.get('aggregate_confidence', 0.5)),
        stocks_analyzed=insight.get('stocks_analyzed', 0),
        key_drivers=insight.get('key_drivers', []),
        top_stocks=top_stocks,
        market_cap_weighted_sentiment=insight.get('market_cap_weighted_return', 
                                                   insight.get('market_cap_weighted_sentiment', 0.5)),
        analysis_timestamp=timestamp,
        risk_factors=insight.get('risk_factors'),
        opportunities=insight.get('opportunities')
    )

