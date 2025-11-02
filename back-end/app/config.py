"""Configuration management for Market Analyst application"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # MongoDB Configuration
    mongodb_uri: str = Field(default="mongodb://localhost:27017", alias="MONGODB_URI")
    database_name: str = Field(default="market_analyst", alias="DATABASE_NAME")
    
    # Ollama Configuration
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="gpt-oss:20b", alias="OLLAMA_MODEL")
    ollama_timeout: int = Field(default=300, alias="OLLAMA_TIMEOUT")
    
    # API Keys
    news_api_key: str = Field(default="", alias="NEWS_API_KEY")
    finnhub_api_key: Optional[str] = Field(default=None, alias="FINNHUB_API_KEY")
    fmp_api_key: str = Field(default="", alias="FMP_API_KEY")
    alpha_vantage_api_key: Optional[str] = Field(default=None, alias="ALPHA_VANTAGE_API_KEY")
    
    # Reddit API (OAuth)
    reddit_client_id: str = Field(default="", alias="REDDIT_CLIENT_ID")
    reddit_client_secret: str = Field(default="", alias="REDDIT_CLIENT_SECRET")
    reddit_user_agent: str = Field(default="Stock-analyst/1.0", alias="REDDIT_USER_AGENT")
    reddit_username: Optional[str] = Field(default=None, alias="REDDIT_USERNAME")
    reddit_password: Optional[str] = Field(default=None, alias="REDDIT_PASSWORD")
    
    # Application Settings
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    enable_caching: bool = Field(default=True, alias="ENABLE_CACHING")
    cache_ttl_minutes: int = Field(default=15, alias="CACHE_TTL_MINUTES")
    
    # Authentication
    secret_key: str = Field(
        default="your-secret-key-change-in-production-use-openssl-rand-hex-32",
        alias="SECRET_KEY",
        description="JWT secret key - MUST change in production"
    )
    
    # API Rate Limits (requests per minute)
    news_api_rate_limit: int = Field(default=5, alias="NEWS_API_RATE_LIMIT")
    fmp_api_rate_limit: int = Field(default=5, alias="FMP_API_RATE_LIMIT")
    reddit_api_rate_limit: int = Field(default=5, alias="REDDIT_API_RATE_LIMIT")
    
    # Analysis Settings
    min_confidence_threshold: float = Field(default=0.3, alias="MIN_CONFIDENCE_THRESHOLD")  # Lowered to be more inclusive
    high_confidence_threshold: float = Field(default=0.85, alias="HIGH_CONFIDENCE_THRESHOLD")
    max_articles_per_run: int = Field(
        default=50,
        alias="MAX_ARTICLES_PER_RUN",
        description="Maximum articles to fetch, process, and analyze for ALL analysis modes. This setting applies to demo, quick, standard, and deep modes - none of them override it."
    )
    
    # Time decay settings for news recency
    recency_24h_weight: float = Field(default=1.0)
    recency_48h_weight: float = Field(default=0.7)
    recency_72h_weight: float = Field(default=0.4)
    
    # Source credibility weights
    source_weights: dict = Field(default={
        "bloomberg": 1.0,
        "reuters": 0.95,
        "wsj": 0.95,
        "ft": 0.9,
        "finnhub": 0.9,
        "marketwatch": 0.88,
        "seekingalpha": 0.85,
        "cnbc": 0.85,
        "alpha_vantage": 0.82,
        "investing.com": 0.80,
        "yahoo": 0.75,
        "benzinga": 0.75,
        "fool": 0.70,
        "reddit": 0.6,
        "rss": 0.75,
        "unknown": 0.5
    })
    
    @property
    def mongodb_url(self) -> str:
        """Get full MongoDB connection URL"""
        return self.mongodb_uri
    
    def get_source_weight(self, source: str) -> float:
        """Get credibility weight for a news source"""
        source_lower = source.lower()
        for key, weight in self.source_weights.items():
            if key in source_lower:
                return weight
        return self.source_weights["unknown"]


# Global settings instance
settings = Settings()

