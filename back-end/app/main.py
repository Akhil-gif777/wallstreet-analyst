"""
Market Analyst - FastAPI Application Entry Point
"""

import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database.mongo import connect_to_mongodb, disconnect_from_mongodb
from app.services.llm import close_llm_client
from app.services.market_data import close_market_data_service
from app.api.routes import router
from app.api.auth_routes import auth_router, user_router

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting Market Analyst application")
    
    try:
        # Connect to MongoDB
        await connect_to_mongodb()
        logger.info("MongoDB connected")
        
        # Additional startup tasks could go here
        
        yield
        
    finally:
        # Shutdown
        logger.info("Shutting down Market Analyst application")
        
        # Close MongoDB connection
        await disconnect_from_mongodb()
        
        # Close LLM client
        await close_llm_client()
        
        # Close market data service
        await close_market_data_service()
        
        logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Market Analyst",
    description="Multi-Agent AI System for Autonomous Market Analysis",
    version="0.1.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)
app.include_router(auth_router)
app.include_router(user_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Market Analyst API",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.log_level.lower()
    )

