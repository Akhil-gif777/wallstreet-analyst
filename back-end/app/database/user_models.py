"""
User and Settings Models for Authentication
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr


class UserPreferences(BaseModel):
    """User settings and preferences"""
    
    # Analysis thresholds
    min_sentiment_score: int = Field(default=70, ge=0, le=100)
    min_confidence_level: int = Field(default=65, ge=0, le=100)
    article_age_limit_hours: int = Field(default=48, ge=1, le=168)
    source_credibility_min: int = Field(default=3, ge=1, le=5)
    
    # Notifications
    notify_high_confidence: bool = Field(default=True)
    notify_market_regime_change: bool = Field(default=True)
    notify_sector_sentiment_shift: bool = Field(default=True)
    notify_analysis_completion: bool = Field(default=False)
    notify_daily_summary: bool = Field(default=True)
    notify_breaking_news: bool = Field(default=True)
    
    # Privacy settings
    enable_2fa: bool = Field(default=False)
    anonymous_analytics: bool = Field(default=True)
    session_timeout_minutes: int = Field(default=30)


class User(BaseModel):
    """User account model"""
    
    id: Optional[str] = Field(default=None, description="MongoDB ObjectId")
    email: EmailStr = Field(..., description="User email (unique)")
    full_name: str = Field(..., description="User's full name")
    company: Optional[str] = Field(default=None, description="Company name")
    password_hash: str = Field(..., description="Bcrypt password hash")
    
    # Account info
    plan_type: str = Field(default="free", description="free | pro | team | enterprise")
    is_active: bool = Field(default=True)
    is_demo: bool = Field(default=False)
    
    # Settings
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "sarah@example.com",
                "full_name": "Sarah Chen",
                "company": "Acme Corp",
                "plan_type": "pro",
                "preferences": {
                    "min_sentiment_score": 70,
                    "notify_high_confidence": True
                }
            }
        }


class UserPublic(BaseModel):
    """Public user data (no sensitive info)"""
    
    id: str
    email: EmailStr
    full_name: str
    company: Optional[str]
    plan_type: str
    preferences: UserPreferences
    created_at: datetime
    last_login: Optional[datetime]


class UserCreate(BaseModel):
    """User registration data"""
    
    email: EmailStr
    full_name: str
    company: Optional[str] = None
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    """User login credentials"""
    
    email: EmailStr
    password: str


class Token(BaseModel):
    """Authentication token response"""
    
    access_token: str
    token_type: str = "bearer"
    user: UserPublic

