"""
Analysis Configuration Models
Defines different analysis modes (demo vs quick vs standard vs deep)
"""

from typing import Literal
from pydantic import BaseModel, Field
from app.config import settings


class AnalysisConfig(BaseModel):
    """Configuration for analysis run"""
    
    mode: Literal["demo", "quick", "standard", "deep"] = Field(
        default="demo",
        description="Analysis depth mode"
    )
    max_articles: int = Field(
        default=5,
        description="Maximum articles to fetch AND process - ALWAYS uses settings.max_articles_per_run"
    )
    max_stocks_to_analyze: int = Field(
        default=3,
        description="Maximum stocks to deeply analyze with AI"
    )
    min_confidence_threshold: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Minimum confidence to include in results"
    )
    enable_deep_llm_analysis: bool = Field(
        default=True,
        description="Whether to run detailed LLM analysis on each stock"
    )


# Predefined analysis modes
# Note: max_articles is set dynamically from settings.max_articles_per_run
ANALYSIS_MODES = {
    "demo": AnalysisConfig(
        mode="demo",
        max_articles=settings.max_articles_per_run,  # Uses config value
        max_stocks_to_analyze=3,
        min_confidence_threshold=0.7,
        enable_deep_llm_analysis=True
    ),
    "quick": AnalysisConfig(
        mode="quick",
        max_articles=settings.max_articles_per_run,  # Uses config value
        max_stocks_to_analyze=15,
        min_confidence_threshold=0.7,
        enable_deep_llm_analysis=True
    ),
    "standard": AnalysisConfig(
        mode="standard",
        max_articles=settings.max_articles_per_run,  # Uses config value
        max_stocks_to_analyze=50,
        min_confidence_threshold=0.6,
        enable_deep_llm_analysis=True
    ),
    "deep": AnalysisConfig(
        mode="deep",
        max_articles=settings.max_articles_per_run,  # Uses config value
        max_stocks_to_analyze=100,
        min_confidence_threshold=0.5,
        enable_deep_llm_analysis=True
    )
}


def get_analysis_config(mode: str = "demo") -> AnalysisConfig:
    """
    Get analysis configuration for specified mode.
    Always uses settings.max_articles_per_run for max_articles.
    """
    config = ANALYSIS_MODES.get(mode, ANALYSIS_MODES["demo"])
    
    # Ensure max_articles always uses config value (in case config changed after module load)
    config.max_articles = settings.max_articles_per_run
    
    return config
