"""MongoDB connection and database utilities"""

import asyncio
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
import structlog

from app.config import settings

logger = structlog.get_logger()

# Global MongoDB client instance
_client: Optional[AsyncIOMotorClient] = None
_database: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongodb() -> None:
    """
    Connect to MongoDB and create database instance.
    Should be called on application startup.
    """
    global _client, _database
    
    try:
        logger.info("Connecting to MongoDB", uri=settings.mongodb_uri)
        _client = AsyncIOMotorClient(
            settings.mongodb_uri,
            serverSelectionTimeoutMS=5000,
            maxPoolSize=50,
            minPoolSize=10
        )
        
        # Verify connection
        await _client.admin.command('ping')
        _database = _client[settings.database_name]
        
        logger.info("Successfully connected to MongoDB", database=settings.database_name)
        
        # Create indexes
        await _create_indexes()
        
    except Exception as e:
        logger.error("Failed to connect to MongoDB", error=str(e))
        raise


async def disconnect_from_mongodb() -> None:
    """
    Disconnect from MongoDB.
    Should be called on application shutdown.
    """
    global _client
    
    if _client:
        logger.info("Disconnecting from MongoDB")
        _client.close()
        _client = None
        logger.info("Successfully disconnected from MongoDB")


def get_database() -> AsyncIOMotorDatabase:
    """Get MongoDB database instance"""
    if _database is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongodb() first.")
    return _database


def get_collection(collection_name: str) -> AsyncIOMotorCollection:
    """Get MongoDB collection by name"""
    db = get_database()
    return db[collection_name]


async def _create_indexes() -> None:
    """Create indexes for all collections"""
    db = get_database()
    
    try:
        # Articles collection indexes
        articles = db["articles"]
        await articles.create_index("content_hash", unique=True)
        await articles.create_index("published_at")
        await articles.create_index("source")
        await articles.create_index("fetched_at")
        
        # Entities collection indexes
        entities = db["entities"]
        await entities.create_index("article_id")
        await entities.create_index("tickers")
        await entities.create_index("sectors")
        
        # Stock insights collection indexes
        stock_insights = db["stock_insights"]
        await stock_insights.create_index("ticker")
        await stock_insights.create_index("sector")
        await stock_insights.create_index("created_at")
        await stock_insights.create_index([("ticker", 1), ("created_at", -1)])
        
        # Sector insights collection indexes
        sector_insights = db["sector_insights"]
        await sector_insights.create_index("sector")
        await sector_insights.create_index("created_at")
        await sector_insights.create_index([("sector", 1), ("created_at", -1)])
        
        # Market reports collection indexes
        market_reports = db["market_reports"]

        # First, drop the old incorrect index if it exists
        try:
            await market_reports.drop_index("date_1")
            logger.info("Dropped old 'date_1' index from market_reports")
        except Exception:
            pass  # Index might not exist, that's fine

        # Create correct indexes on report_date (not 'date')
        await market_reports.create_index("report_date")
        await market_reports.create_index("report_id", unique=True)
        
        logger.info("Successfully created database indexes")
        
    except Exception as e:
        logger.warning("Error creating indexes (may already exist)", error=str(e))


async def health_check() -> bool:
    """Check if MongoDB connection is healthy"""
    try:
        if _client is None:
            return False
        await _client.admin.command('ping')
        return True
    except Exception as e:
        logger.error("MongoDB health check failed", error=str(e))
        return False

