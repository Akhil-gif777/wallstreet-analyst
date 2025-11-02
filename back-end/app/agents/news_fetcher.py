"""
Agent 1: News Fetcher
Fetches 100-300 articles/day from multiple sources with deduplication
"""

from typing import Dict, List
from datetime import datetime
import structlog

from langgraph.graph import StateGraph
from app.database.models import Article
from app.database.mongo import get_collection
from app.services.news_apis import NewsAggregator
from app.utils.deduplication import deduplicate_articles
from app.config import settings

logger = structlog.get_logger()


class NewsFetcherAgent:
    """Agent responsible for fetching and deduplicating news articles"""
    
    def __init__(self):
        self.news_aggregator = NewsAggregator()
        self.max_articles = settings.max_articles_per_run
    
    async def execute(self, state: Dict) -> Dict:
        """
        Execute news fetching pipeline.
        
        Args:
            state: LangGraph state dictionary
            
        Returns:
            Updated state with 'articles' key
        """
        logger.info("Starting news fetching agent")
        
        try:
            # ALWAYS use settings.max_articles_per_run from config
            # Analysis modes do NOT override - they all use the same config value
            max_articles = self.max_articles  # This is settings.max_articles_per_run
            
            logger.info(
                "News fetching configuration",
                max_articles=max_articles,
                source="settings.max_articles_per_run",
                mode=state.get("analysis_config", {}).get("mode", "unknown")
            )
            
            # Fetch from all sources
            raw_articles = await self.news_aggregator.fetch_all_news(
                max_articles=max_articles
            )
            
            logger.info("Fetched raw articles", count=len(raw_articles))
            
            # Convert to dict format for deduplication
            article_dicts = [
                article.model_dump(exclude={'id'})
                for article in raw_articles
            ]
            
            # Deduplicate articles
            unique_articles_dict = deduplicate_articles(article_dicts)
            
            logger.info(
                "Deduplication complete",
                original=len(article_dicts),
                unique=len(unique_articles_dict)
            )
            
            # Store in MongoDB
            articles_collection = get_collection("articles")
            stored_articles = []
            
            for article_dict in unique_articles_dict:
                try:
                    # Check if article already exists by hash
                    existing = await articles_collection.find_one(
                        {"content_hash": article_dict["content_hash"]}
                    )
                    
                    if existing:
                        # Update fetched_at timestamp to show it was just processed
                        await articles_collection.update_one(
                            {"_id": existing["_id"]},
                            {"$set": {"fetched_at": datetime.utcnow()}}
                        )
                        article_dict["id"] = str(existing["_id"])
                        stored_articles.append(article_dict)
                        continue
                    
                    # Insert new article
                    result = await articles_collection.insert_one(article_dict)
                    article_dict["id"] = str(result.inserted_id)
                    stored_articles.append(article_dict)
                    
                except Exception as e:
                    logger.warning(
                        "Failed to store article",
                        title=article_dict.get("title", "")[:50],
                        error=str(e)
                    )
            
            logger.info("Articles stored in database", count=len(stored_articles))
            
            # Update state
            state["articles"] = stored_articles
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["articles_fetched"] = len(stored_articles)
            state["metadata"]["fetch_timestamp"] = datetime.utcnow().isoformat()
            
            return state
            
        except Exception as e:
            logger.error("News fetcher agent failed", error=str(e), exc_info=True)
            
            # Return state with error but continue pipeline
            state["articles"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "NewsFetcherAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            
            return state
    
    async def close(self):
        """Cleanup resources"""
        await self.news_aggregator.close()


async def news_fetcher_node(state: Dict) -> Dict:
    """LangGraph node function for news fetcher"""
    agent = NewsFetcherAgent()
    try:
        return await agent.execute(state)
    finally:
        await agent.close()

