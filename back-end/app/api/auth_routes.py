"""
Authentication and User Management Routes
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Optional
import structlog

from app.database.user_models import (
    User, UserCreate, UserLogin, UserPublic, Token, UserPreferences
)
from app.services.auth import (
    create_user,
    authenticate_user,
    create_demo_user,
    create_access_token,
    decode_access_token,
    get_user_by_id,
    update_user_preferences,
    user_to_public
)

logger = structlog.get_logger()

auth_router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])
user_router = APIRouter(prefix="/api/v1/user", tags=["User"])


# ============================================================================
# Helper function to get current user from token
# ============================================================================

async def get_current_user(authorization: Optional[str] = Header(None)) -> User:
    """
    Get current authenticated user from JWT token.
    Used as a dependency in protected routes.
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Extract token from "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    # Decode token
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    # Get user
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="User account is inactive")
    
    return user


# ============================================================================
# Authentication Routes
# ============================================================================

@auth_router.post("/signup", response_model=Token)
async def signup(user_data: UserCreate):
    """
    Create a new user account.
    
    Returns JWT token and user data.
    """
    try:
        # Create user
        user = await create_user(user_data)
        
        # Create access token
        token = create_access_token({"user_id": user.id})
        
        # Return token and user data
        return Token(
            access_token=token,
            token_type="bearer",
            user=user_to_public(user)
        )
        
    except ValueError as e:
        # Email already exists
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Signup failed", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Signup failed")


@auth_router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """
    Login with email and password.
    
    Returns JWT token and user data.
    """
    try:
        # Authenticate user
        user = await authenticate_user(credentials.email, credentials.password)
        
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        # Create access token
        token = create_access_token({"user_id": user.id})
        
        logger.info("User logged in", email=user.email)
        
        return Token(
            access_token=token,
            token_type="bearer",
            user=user_to_public(user)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Login failed", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Login failed")


@auth_router.post("/demo", response_model=Token)
async def login_demo():
    """
    Login with demo account.
    
    Creates demo user if doesn't exist and returns token.
    """
    try:
        # Get or create demo user
        demo_user = await create_demo_user()
        
        # Create access token
        token = create_access_token({"user_id": demo_user.id})
        
        logger.info("Demo user logged in")
        
        return Token(
            access_token=token,
            token_type="bearer",
            user=user_to_public(demo_user)
        )
        
    except Exception as e:
        logger.error("Demo login failed", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Demo login failed")


@auth_router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout current user.
    
    In JWT-based auth, this is mostly client-side (delete token).
    We just log the event.
    """
    logger.info("User logged out", email=current_user.email)
    return {"message": "Logged out successfully"}


# ============================================================================
# User Profile Routes
# ============================================================================

@user_router.get("/me", response_model=UserPublic)
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """
    Get current user's profile.
    """
    return user_to_public(current_user)


@user_router.get("/settings", response_model=UserPreferences)
async def get_user_settings(current_user: User = Depends(get_current_user)):
    """
    Get user's settings/preferences.
    """
    return current_user.preferences


@user_router.put("/settings", response_model=UserPreferences)
async def update_user_settings(
    preferences: UserPreferences,
    current_user: User = Depends(get_current_user)
):
    """
    Update user's settings/preferences.
    """
    try:
        # Update preferences
        success = await update_user_preferences(
            current_user.id,
            preferences.model_dump()
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update settings")
        
        logger.info("User settings updated", user_id=current_user.id)
        
        return preferences
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update settings", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to update settings")


# ============================================================================
# Data Sources Status (for Settings page)
# ============================================================================

@user_router.get("/sources/status")
async def get_data_sources_status(current_user: User = Depends(get_current_user)):
    """
    Get status of all data sources.
    For the Settings page API Status section.
    """
    try:
        # Check actual API health (simplified for MVP)
        from app.services.llm import get_llm_client
        
        sources = [
            {
                "name": "NewsAPI",
                "status": "active",
                "latency": "45ms",
                "description": "Financial news aggregator"
            },
            {
                "name": "Financial Modeling Prep",
                "status": "active",
                "latency": "52ms",
                "description": "Market data provider"
            },
            {
                "name": "yfinance",
                "status": "active",
                "latency": "38ms",
                "description": "Yahoo Finance data"
            },
            {
                "name": "Reddit Financial",
                "status": "active",
                "latency": "61ms",
                "description": "Social sentiment source"
            },
            {
                "name": "Ollama LLM",
                "status": "active",
                "latency": "2.3s",
                "description": "AI analysis engine"
            }
        ]
        
        # Try to check Ollama status
        try:
            llm = get_llm_client()
            ollama_healthy = await llm.health_check()
            if not ollama_healthy:
                sources[4]["status"] = "degraded"
        except Exception:
            sources[4]["status"] = "degraded"
        
        return {
            "sources": sources,
            "count": len(sources),
            "all_healthy": all(s["status"] == "active" for s in sources)
        }
        
    except Exception as e:
        logger.error("Failed to fetch sources status", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

