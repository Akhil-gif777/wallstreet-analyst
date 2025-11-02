"""
Agent 2: Entity Extractor
Extracts companies, tickers, sectors, themes, and catalysts using LLM
"""

from typing import Dict, List, Any
from datetime import datetime
import structlog

from app.database.models import ExtractedEntities
from app.database.mongo import get_collection
from app.services.llm import get_llm_client
from app.utils.validators import validate_ticker, extract_tickers_from_text, fuzzy_match_ticker
from app.utils.taxonomies import GICS_SECTORS, find_sector_by_keywords

logger = structlog.get_logger()

# Known tickers for fuzzy matching
KNOWN_TICKERS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "AMD", "INTC", "NFLX",
    "JPM", "BAC", "GS", "MS", "WMT", "PG", "JNJ", "UNH", "XOM", "CVX", "COP",
    "HD", "MCD", "NKE", "SBUX", "DIS", "PYPL", "V", "MA", "ADBE", "CRM", "ORCL"
]


class EntityExtractorAgent:
    """Agent for extracting entities from articles using LLM"""
    
    def __init__(self):
        self.llm = get_llm_client()
        self.extraction_prompt_template = self._build_prompt_template()
    
    def _build_prompt_template(self) -> str:
        """Build few-shot prompt for entity extraction"""
        return """You are a financial entity extraction expert. Extract the following from the article:

1. **tickers**: US stock ticker symbols (NYSE/NASDAQ only) mentioned (e.g., NVDA, AMD, AAPL)
2. **sectors**: Industry sectors mentioned (e.g., Technology, Energy, Healthcare)
3. **themes**: Key investment themes (e.g., AI boom, rate cuts, earnings beat)
4. **catalyst_type**: Type of market catalyst (choose ONE: earnings, merger, policy, product, macro, other)

IMPORTANT RULES:
- ONLY extract US stock tickers (NYSE, NASDAQ, AMEX exchanges)
- IGNORE foreign stocks (e.g., stocks with .L, .TO, .AX suffixes)
- IGNORE companies not publicly traded in the US
- Only extract tickers that are clearly stock tickers, not generic words
- Only extract sectors that match: {sectors}
- Themes should be concise (2-5 words each)
- Extract 1-5 most important themes
- Be conservative - only extract what you're confident about
- If company names are mentioned (e.g., "Apple", "Microsoft"), extract their ticker symbols (AAPL, MSFT)

EXAMPLES:

Example 1 - Earnings Report:
Article: "Apple Inc. (AAPL) reported record quarterly earnings of $97.3 billion, beating analyst expectations. The iPhone maker saw strong growth in services revenue."
Output: {{"tickers": ["AAPL"], "sectors": ["Information Technology"], "themes": ["earnings beat", "services growth"], "catalyst_type": "earnings", "confidence": 0.95}}

Example 2 - Multiple Stocks:
Article: "The semiconductor sector rallied today with NVIDIA and AMD leading gains. NVIDIA shares jumped 8% on strong AI chip demand while AMD rose 5% on datacenter growth."
Output: {{"tickers": ["NVDA", "AMD"], "sectors": ["Information Technology"], "themes": ["semiconductor rally", "AI chip demand"], "catalyst_type": "product", "confidence": 0.92}}

Example 3 - Company Names to Tickers:
Article: "Tech giants Microsoft, Amazon, and Google parent Alphabet saw their shares rise as cloud computing revenue exceeded forecasts."
Output: {{"tickers": ["MSFT", "AMZN", "GOOGL"], "sectors": ["Information Technology"], "themes": ["cloud computing growth", "revenue beat"], "catalyst_type": "earnings", "confidence": 0.90}}

Example 4 - Sector Without Specific Tickers:
Article: "Healthcare stocks declined amid concerns over Medicare pricing reforms that could impact pharmaceutical companies' margins."
Output: {{"tickers": [], "sectors": ["Health Care"], "themes": ["Medicare pricing reform", "margin pressure"], "catalyst_type": "policy", "confidence": 0.85}}

Example 5 - Merger Activity:
Article: "Broadcom Inc. (AVGO) announced plans to acquire VMware in a deal valued at $61 billion, combining semiconductor and software infrastructure capabilities."
Output: {{"tickers": ["AVGO"], "sectors": ["Information Technology"], "themes": ["mega acquisition", "infrastructure consolidation"], "catalyst_type": "merger", "confidence": 0.93}}

Now extract from the following article. Remember: extract ticker symbols even if only company names are mentioned, but be conservative and only extract what you're confident about.

Article Title: {title}

Article Content:
{content}

Extract entities as JSON:"""
    
    async def execute(self, state: Dict) -> Dict:
        """
        Execute entity extraction on all articles.
        
        Args:
            state: LangGraph state with 'articles' key
            
        Returns:
            Updated state with 'entities' key
        """
        logger.info("Starting entity extractor agent")
        
        articles = state.get("articles", [])
        if not articles:
            logger.warning("No articles to process")
            state["entities"] = []
            return state
        
        # ALWAYS use settings.max_articles_per_run from config
        # Process all articles that were fetched (they're already limited by config)
        # No need to further limit - news_fetcher already respected the config
        from app.config import settings
        max_articles_to_process = settings.max_articles_per_run
        
        # Limit articles to process (they should already be limited by news_fetcher)
        articles_to_process = articles[:max_articles_to_process]
        
        logger.info(
            "Entity extraction configuration",
            total_articles=len(articles),
            will_process=len(articles_to_process),
            config_limit=settings.max_articles_per_run
        )
        
        try:
            entities_list = []
            
            for article in articles_to_process:
                try:
                    extracted = await self._extract_from_article(article)
                    if extracted:
                        entities_list.append(extracted)
                    
                except Exception as e:
                    logger.warning(
                        "Failed to extract entities from article",
                        article_id=article.get("id"),
                        error=str(e)
                    )
            
            logger.info("Entity extraction complete", count=len(entities_list))
            
            # Store in MongoDB
            entities_collection = get_collection("entities")
            stored_entities = []
            
            for entity_dict in entities_list:
                try:
                    # Check if already exists
                    existing = await entities_collection.find_one(
                        {"article_id": entity_dict["article_id"]}
                    )
                    
                    if existing:
                        entity_dict["id"] = str(existing["_id"])
                        stored_entities.append(entity_dict)
                        continue
                    
                    # Insert new
                    result = await entities_collection.insert_one(entity_dict)
                    entity_dict["id"] = str(result.inserted_id)
                    stored_entities.append(entity_dict)
                    
                except Exception as e:
                    logger.warning("Failed to store entity", error=str(e))
            
            logger.info("Entities stored", count=len(stored_entities))
            
            # Update state
            state["entities"] = stored_entities
            state["metadata"] = state.get("metadata", {})
            state["metadata"]["entities_extracted"] = len(stored_entities)
            
            return state
            
        except Exception as e:
            logger.error("Entity extractor agent failed", error=str(e), exc_info=True)
            state["entities"] = []
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "EntityExtractorAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    async def _extract_from_article(self, article: Dict) -> Dict[str, Any]:
        """Extract entities from single article"""
        title = article.get("title", "")
        content = article.get("content", "")
        article_id = article.get("id")
        
        if not title or not content:
            return None
        
        # Build prompt
        sectors_list = ", ".join(GICS_SECTORS.keys())
        prompt = self.extraction_prompt_template.format(
            sectors=sectors_list,
            title=title,
            content=content[:1500]  # Limit content length for token efficiency
        )
        
        try:
            # Get LLM extraction
            response = await self.llm.generate_json(
                prompt=prompt,
                temperature=0.3
            )
            
            # Validate and clean tickers
            raw_tickers = response.get("tickers", [])
            validated_tickers = self._validate_tickers(raw_tickers, content)
            
            # Validate sectors
            raw_sectors = response.get("sectors", [])
            validated_sectors = self._validate_sectors(raw_sectors)
            
            # Get themes
            themes = response.get("themes", [])[:5]  # Max 5 themes
            
            # Get catalyst type
            catalyst_type = response.get("catalyst_type", "other")
            if catalyst_type not in ["earnings", "merger", "policy", "product", "macro", "other"]:
                catalyst_type = "other"
            
            # Get confidence
            confidence = float(response.get("confidence", 0.5))
            confidence = max(0.0, min(1.0, confidence))
            
            # Create entity object
            entity = {
                "article_id": article_id,
                "tickers": validated_tickers,
                "sectors": validated_sectors,
                "themes": themes,
                "catalyst_type": catalyst_type,
                "extraction_confidence": confidence,
                "raw_llm_response": str(response),
                "extracted_at": datetime.utcnow()
            }
            
            logger.debug(
                "Extracted entities",
                article_id=article_id,
                tickers=validated_tickers,
                sectors=validated_sectors
            )
            
            return entity
            
        except Exception as e:
            logger.error("LLM extraction failed", article_id=article_id, error=str(e))
            return None
    
    def _validate_tickers(self, raw_tickers: List[str], context: str) -> List[str]:
        """Validate and clean ticker list"""
        validated = []
        
        for ticker in raw_tickers:
            # Normalize
            ticker = ticker.strip().upper()
            
            # Filter out obvious foreign exchange suffixes
            if any(suffix in ticker for suffix in [".L", ".TO", ".AX", ".HK", ".T"]):
                logger.debug("Skipping foreign ticker", ticker=ticker)
                continue
            
            # Filter out tickers with country codes
            if ticker.startswith(("NSE:", "BSE:", "LON:", "TSE:")):
                logger.debug("Skipping foreign exchange ticker", ticker=ticker)
                continue
            
            # Basic validation
            is_valid, normalized, confidence = validate_ticker(ticker, context)
            
            if is_valid and confidence >= 0.5:
                # Try fuzzy match if not in known tickers
                if ticker not in KNOWN_TICKERS:
                    matched = fuzzy_match_ticker(ticker, KNOWN_TICKERS, threshold=0.85)
                    if matched:
                        ticker = matched
                
                if ticker not in validated:
                    validated.append(ticker)
        
        return validated
    
    def _validate_sectors(self, raw_sectors: List[str]) -> List[str]:
        """Validate sector names against GICS taxonomy"""
        validated = []
        
        for sector in raw_sectors:
            sector = sector.strip()
            
            # Check if valid GICS sector
            for gics_sector in GICS_SECTORS.keys():
                if sector.lower() == gics_sector.lower():
                    if gics_sector not in validated:
                        validated.append(gics_sector)
                    break
        
        return validated


async def entity_extractor_node(state: Dict) -> Dict:
    """LangGraph node function for entity extractor"""
    agent = EntityExtractorAgent()
    return await agent.execute(state)

