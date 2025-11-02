"""News API clients for NewsAPI, Financial Modeling Prep, Reddit, Finnhub, Alpha Vantage, and RSS"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential
import aiohttp
import praw
from praw.models import Submission
import feedparser
import structlog

from app.config import settings
from app.database.models import Article

logger = structlog.get_logger()


class NewsAPIClient:
    """Client for NewsAPI.org"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.news_api_key
        self.base_url = "https://newsapi.org/v2"
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def fetch_everything(
        self,
        query: str = "(\"stock market\" OR \"shares trade\" OR \"ticker symbol\" OR \"earnings report\" OR \"quarterly results\" OR \"SEC filing\" OR \"publicly traded\") AND (\"stock price\" OR \"earnings\" OR \"revenue\" OR \"NYSE\" OR \"NASDAQ\")",
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
        language: str = "en",
        page_size: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Fetch articles from NewsAPI /everything endpoint.
        
        Args:
            query: Search query
            from_date: Start date (defaults to 24 hours ago)
            to_date: End date (defaults to now)
            language: Language code
            page_size: Results per page (max 100)
            
        Returns:
            List of article dictionaries
        """
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        if from_date is None:
            from_date = datetime.utcnow() - timedelta(days=1)
        
        if to_date is None:
            to_date = datetime.utcnow()
        
        params = {
            "q": query,
            "from": from_date.strftime("%Y-%m-%d"),
            "to": to_date.strftime("%Y-%m-%d"),
            "language": language,
            "pageSize": page_size,
            "sortBy": "publishedAt",
            # Domain filtering removed - NewsAPI free tier doesn't support premium sources
            # Sources will be filtered by quality scoring later in the pipeline
            "apiKey": self.api_key
        }
        
        try:
            logger.info("Fetching from NewsAPI", query=query, from_date=from_date)
            
            async with self.session.get(
                f"{self.base_url}/everything",
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                data = await response.json()
                
                articles = data.get("articles", [])
                logger.info("NewsAPI fetch completed", count=len(articles))
                
                return articles
                
        except aiohttp.ClientError as e:
            logger.error("NewsAPI request failed", error=str(e))
            return []
    
    async def fetch_top_headlines(
        self,
        category: str = "business",
        country: str = "us",
        page_size: int = 100
    ) -> List[Dict[str, Any]]:
        """Fetch top headlines"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        params = {
            "category": category,
            "country": country,
            "pageSize": page_size,
            "apiKey": self.api_key
        }
        
        try:
            async with self.session.get(
                f"{self.base_url}/top-headlines",
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                data = await response.json()
                
                articles = data.get("articles", [])
                logger.info("NewsAPI headlines fetched", count=len(articles))
                
                return articles
                
        except aiohttp.ClientError as e:
            logger.error("NewsAPI headlines request failed", error=str(e))
            return []


class FMPClient:
    """Client for Financial Modeling Prep API"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.fmp_api_key
        self.base_url = "https://financialmodelingprep.com/api/v3"
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def fetch_stock_news(
        self,
        tickers: Optional[List[str]] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Fetch stock news from FMP using earnings calendar and press releases.
        Note: /stock_news endpoint is legacy and not available for new accounts.
        
        Args:
            tickers: List of ticker symbols (optional)
            limit: Number of articles to fetch
            
        Returns:
            List of article dictionaries
        """
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        # Note: /stock_news is legacy endpoint (deprecated Aug 31, 2025)
        # For new FMP accounts, we'll use alternative endpoints:
        # 1. Earnings calendar (free tier)
        # 2. General market news (if available)
        
        try:
            logger.info("Fetching from FMP (using earnings calendar)", limit=limit)
            
            # Try earnings calendar endpoint (available on free tier)
            url = f"{self.base_url}/earning_calendar"
            params = {
                "limit": min(limit, 50),  # Earnings calendar has lower limits
                "apikey": self.api_key
            }
            
            async with self.session.get(
                url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # Convert earnings to article format
                    articles = self._convert_earnings_to_articles(data)
                    
                    logger.info("FMP earnings fetch completed", count=len(articles))
                    return articles
                elif response.status == 403:
                    logger.warning("FMP endpoint not available on free tier, skipping FMP")
                    return []
                else:
                    response.raise_for_status()
                    return []
                
        except aiohttp.ClientError as e:
            logger.warning("FMP fetch failed (endpoint may be restricted on free tier)", error=str(e))
            return []
    
    def _convert_earnings_to_articles(self, earnings_data: List[Dict]) -> List[Dict[str, Any]]:
        """Convert earnings calendar data to article format"""
        articles = []
        
        for earning in earnings_data:
            symbol = earning.get("symbol")
            date = earning.get("date")
            eps = earning.get("eps")
            eps_estimated = earning.get("epsEstimated")
            revenue = earning.get("revenue")
            
            if not symbol or not date:
                continue
            
            # Create article-like structure from earnings data
            title = f"{symbol} Earnings Report - {date}"
            
            content = f"Earnings report for {symbol}. "
            if eps and eps_estimated:
                beat_miss = "beat" if eps > eps_estimated else "missed"
                content += f"EPS: ${eps} vs ${eps_estimated} estimated ({beat_miss} expectations). "
            if revenue:
                content += f"Revenue: ${revenue}B. "
            
            articles.append({
                "title": title,
                "text": content,
                "publishedDate": date,
                "symbol": symbol,
                "site": "fmp_earnings",
                "url": f"https://financialmodelingprep.com/financial-summary/{symbol}"
            })
        
        return articles
    
    async def fetch_press_releases(
        self,
        ticker: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Fetch press releases for specific ticker"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        url = f"{self.base_url}/press-releases/{ticker}"
        params = {"limit": limit, "apikey": self.api_key}
        
        try:
            async with self.session.get(
                url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                releases = await response.json()
                
                return releases
                
        except aiohttp.ClientError as e:
            logger.error("FMP press releases request failed", ticker=ticker, error=str(e))
            return []


class RedditClient:
    """Client for Reddit API using PRAW"""
    
    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        self.client_id = client_id or settings.reddit_client_id
        self.client_secret = client_secret or settings.reddit_client_secret
        self.user_agent = user_agent or settings.reddit_user_agent
        
        # Initialize PRAW Reddit instance
        # For "personal use script" apps, we need username/password
        if settings.reddit_username and settings.reddit_password:
            self.reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                username=settings.reddit_username,
                password=settings.reddit_password,
                user_agent=self.user_agent
            )
        else:
            # Fallback to read-only without auth (may fail)
            self.reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent
            )
            self.reddit.read_only = True
    
    async def fetch_subreddit_posts(
        self,
        subreddit: str = "wallstreetbets",
        limit: int = 100,
        time_filter: str = "day"
    ) -> List[Dict[str, Any]]:
        """
        Fetch posts from a subreddit.
        Note: PRAW is sync, so we run it in executor.
        
        Args:
            subreddit: Subreddit name
            limit: Number of posts to fetch
            time_filter: Time filter (day, week, month)
            
        Returns:
            List of post dictionaries
        """
        try:
            logger.info("Fetching from Reddit", subreddit=subreddit, limit=limit)
            
            # Run in thread pool since PRAW is synchronous
            loop = asyncio.get_event_loop()
            posts = await loop.run_in_executor(
                None,
                self._fetch_posts_sync,
                subreddit,
                limit,
                time_filter
            )
            
            logger.info("Reddit fetch completed", count=len(posts))
            return posts
            
        except Exception as e:
            logger.error("Reddit fetch failed", subreddit=subreddit, error=str(e))
            return []
    
    def _fetch_posts_sync(
        self,
        subreddit: str,
        limit: int,
        time_filter: str
    ) -> List[Dict[str, Any]]:
        """Synchronous helper to fetch Reddit posts"""
        posts = []
        
        try:
            sub = self.reddit.subreddit(subreddit)
            
            # Fetch hot posts
            for submission in sub.hot(limit=limit):
                # Filter out stickied posts
                if submission.stickied:
                    continue
                
                posts.append({
                    "title": submission.title,
                    "content": submission.selftext or "",
                    "url": f"https://reddit.com{submission.permalink}",
                    "score": submission.score,
                    "num_comments": submission.num_comments,
                    "created_utc": datetime.fromtimestamp(submission.created_utc),
                    "author": str(submission.author) if submission.author else "[deleted]",
                    "subreddit": subreddit
                })
            
        except Exception as e:
            logger.error("Error fetching Reddit posts", error=str(e))
        
        return posts
    
    async def fetch_multiple_subreddits(
        self,
        subreddits: List[str] = None,
        limit_per_sub: int = 50
    ) -> List[Dict[str, Any]]:
        """Fetch from multiple finance-related subreddits"""
        if subreddits is None:
            subreddits = [
                "wallstreetbets",
                "stocks",
                "investing",
                "StockMarket",
                "options"
            ]
        
        all_posts = []
        
        for subreddit in subreddits:
            posts = await self.fetch_subreddit_posts(
                subreddit=subreddit,
                limit=limit_per_sub
            )
            all_posts.extend(posts)
            
            # Rate limiting
            await asyncio.sleep(1)
        
        return all_posts


class FinnhubClient:
    """Client for Finnhub Stock API"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.finnhub_api_key
        self.base_url = "https://finnhub.io/api/v1"
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def fetch_market_news(self, category: str = "general", limit: int = 100) -> List[Dict[str, Any]]:
        """Fetch general market news"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        if not self.api_key:
            logger.warning("Finnhub API key not configured, skipping")
            return []
        
        url = f"{self.base_url}/news"
        params = {
            "category": category,
            "token": self.api_key
        }
        
        try:
            async with self.session.get(
                url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                news = await response.json()
                
                # Limit results
                if len(news) > limit:
                    news = news[:limit]
                
                logger.info("Finnhub market news fetched", count=len(news))
                return news
                
        except aiohttp.ClientError as e:
            logger.error("Finnhub request failed", error=str(e))
            return []
    
    async def fetch_company_news(self, ticker: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch company-specific news"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        if not self.api_key:
            return []
        
        # Get date range (last 7 days)
        from_date = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
        to_date = datetime.utcnow().strftime("%Y-%m-%d")
        
        url = f"{self.base_url}/company-news"
        params = {
            "symbol": ticker,
            "from": from_date,
            "to": to_date,
            "token": self.api_key
        }
        
        try:
            async with self.session.get(
                url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                news = await response.json()
                
                if len(news) > limit:
                    news = news[:limit]
                
                return news
                
        except aiohttp.ClientError as e:
            logger.error("Finnhub company news failed", ticker=ticker, error=str(e))
            return []


class AlphaVantageClient:
    """Client for Alpha Vantage News API"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.alpha_vantage_api_key
        self.base_url = "https://www.alphavantage.co/query"
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def fetch_news_sentiment(
        self,
        tickers: Optional[List[str]] = None,
        topics: str = "earnings,technology,finance",
        limit: int = 200
    ) -> List[Dict[str, Any]]:
        """Fetch news with sentiment from Alpha Vantage"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        if not self.api_key:
            logger.warning("Alpha Vantage API key not configured, skipping")
            return []
        
        params = {
            "function": "NEWS_SENTIMENT",
            "topics": topics,
            "limit": limit,
            "apikey": self.api_key
        }
        
        # Add tickers if provided
        if tickers:
            params["tickers"] = ",".join(tickers[:5])  # Max 5 tickers per call
        
        try:
            logger.info("Fetching from Alpha Vantage", topics=topics)
            
            async with self.session.get(
                self.base_url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                data = await response.json()
                
                news = data.get("feed", [])
                logger.info("Alpha Vantage fetch completed", count=len(news))
                
                return news
                
        except aiohttp.ClientError as e:
            logger.error("Alpha Vantage request failed", error=str(e))
            return []


class RSSFeedClient:
    """Client for RSS feeds from financial news sources"""
    
    # Top financial RSS feeds - stock-focused sources
    FEEDS = {
        # Original feeds
        "yahoo_finance": "https://finance.yahoo.com/news/rssindex",
        "marketwatch": "https://www.marketwatch.com/rss/topstories",
        "seeking_alpha": "https://seekingalpha.com/feed.xml",
        "investing_com": "https://www.investing.com/rss/news.rss",
        "benzinga": "https://www.benzinga.com/feed",
        "fool": "https://www.fool.com/feeds/index.aspx",

        # Additional stock-specific feeds
        "cnbc_markets": "https://www.cnbc.com/id/10000664/device/rss/rss.html",  # CNBC Markets
        "reuters_business": "https://www.reutersagency.com/feed/?taxonomy=best-topics&post_type=best",  # Reuters Business
        "ft_markets": "https://www.ft.com/markets?format=rss",  # Financial Times Markets
        "wsj_markets": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",  # Wall Street Journal Markets
        "bloomberg_markets": "https://www.bloomberg.com/feed/podcast/market-movers.xml",  # Bloomberg Markets
        "barrons": "https://www.barrons.com/articles/rss",  # Barron's
    }
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_feed(self, feed_url: str) -> List[Dict[str, Any]]:
        """Fetch and parse a single RSS feed"""
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            async with self.session.get(
                feed_url,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                xml_content = await response.text()
                
                # Parse RSS in thread pool (feedparser is sync)
                loop = asyncio.get_event_loop()
                feed = await loop.run_in_executor(
                    None,
                    feedparser.parse,
                    xml_content
                )
                
                articles = []
                for entry in feed.entries[:50]:  # Limit to 50 per feed
                    articles.append({
                        "title": entry.get("title", ""),
                        "content": entry.get("summary", "") or entry.get("description", ""),
                        "url": entry.get("link", ""),
                        "published": entry.get("published_parsed"),
                        "source": feed.feed.get("title", "RSS")
                    })
                
                return articles
                
        except Exception as e:
            logger.warning("RSS feed fetch failed", url=feed_url, error=str(e))
            return []
    
    async def fetch_all_feeds(self, limit_per_feed: int = 30) -> List[Dict[str, Any]]:
        """Fetch from all RSS feeds in parallel"""
        logger.info("Fetching from RSS feeds", count=len(self.FEEDS))
        
        tasks = [
            self.fetch_feed(url)
            for url in self.FEEDS.values()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_articles = []
        for result in results:
            if isinstance(result, Exception):
                continue
            all_articles.extend(result[:limit_per_feed])
        
        logger.info("RSS feeds fetch completed", count=len(all_articles))
        return all_articles


class NewsAggregator:
    """Aggregates news from all sources"""
    
    def __init__(self):
        self.newsapi = NewsAPIClient()
        self.fmp = FMPClient()
        self.reddit = RedditClient()
        self.finnhub = FinnhubClient()
        self.alpha_vantage = AlphaVantageClient()
        self.rss = RSSFeedClient()
    
    async def fetch_all_news(
        self,
        max_articles: int = 300
    ) -> List[Article]:
        """
        Fetch news from all sources.
        
        Args:
            max_articles: Maximum total articles to return
            
        Returns:
            List of Article objects
        """
        logger.info("Starting news aggregation from all sources")
        
        # For demo mode (5 articles), fetch much less from each source
        if max_articles <= 5:
            # Ultra-minimal fetch for demo mode
            newsapi_page_size = 5
            reddit_limit = 10  # Will be limited further
            finnhub_limit = 5
            alpha_limit = 5
            rss_limit_per_feed = 2
        elif max_articles <= 50:
            # Optimized 50-article mode with proportional distribution:
            # NewsAPI: 15, FMP: 10, Alpha Vantage: 15, Finnhub: 5, Reddit: 5, RSS: remaining
            newsapi_page_size = 15
            reddit_limit = 10  # 5 articles total from Reddit
            finnhub_limit = 10
            alpha_limit = 15
            rss_limit_per_feed = 10  # With ~12 feeds = ~60 articles available, will be filtered down
        else:
            # Standard/deep mode - use defaults
            newsapi_page_size = 100
            reddit_limit = 100
            finnhub_limit = 100
            alpha_limit = 50
            rss_limit_per_feed = 30
        
        # Fetch from all 6 sources in parallel with limits
        newsapi_task = self.newsapi.fetch_everything(page_size=min(newsapi_page_size, 100))
        fmp_task = self.fmp.fetch_stock_news()
        # Reddit: limit_per_sub for demo mode, but we'll only use 1-2 posts total
        reddit_limit_per_sub = reddit_limit
        #2 if max_articles <= 5 else (reddit_limit // 5)
        reddit_task = self.reddit.fetch_multiple_subreddits(limit_per_sub=reddit_limit_per_sub)
        finnhub_task = self.finnhub.fetch_market_news(limit=finnhub_limit)
        alpha_vantage_task = self.alpha_vantage.fetch_news_sentiment(limit=alpha_limit)
        rss_task = self.rss.fetch_all_feeds(limit_per_feed=rss_limit_per_feed)
        
        newsapi_articles, fmp_articles, reddit_posts, finnhub_news, alpha_news, rss_articles = await asyncio.gather(
            newsapi_task,
            fmp_task,
            reddit_task,
            finnhub_task,
            alpha_vantage_task,
            rss_task,
            return_exceptions=True
        )
        
        # Handle exceptions
        if isinstance(newsapi_articles, Exception):
            logger.error("NewsAPI failed", error=str(newsapi_articles))
            newsapi_articles = []
        
        if isinstance(fmp_articles, Exception):
            logger.error("FMP failed", error=str(fmp_articles))
            fmp_articles = []
        
        if isinstance(reddit_posts, Exception):
            logger.error("Reddit failed", error=str(reddit_posts))
            reddit_posts = []
        
        if isinstance(finnhub_news, Exception):
            logger.error("Finnhub failed", error=str(finnhub_news))
            finnhub_news = []
        
        if isinstance(alpha_news, Exception):
            logger.error("Alpha Vantage failed", error=str(alpha_news))
            alpha_news = []
        
        if isinstance(rss_articles, Exception):
            logger.error("RSS feeds failed", error=str(rss_articles))
            rss_articles = []
        
        # Convert articles from all sources
        # Strategy: Interleave sources to ensure diversity before limiting to max_articles
        
        converted_by_source = {}
        
        # Convert NewsAPI articles
        converted_by_source["newsapi"] = []
        for raw in newsapi_articles:
            try:
                article = self._convert_newsapi_article(raw)
                if article:
                    converted_by_source["newsapi"].append(article)
            except Exception as e:
                logger.warning("Failed to convert NewsAPI article", error=str(e))
        
        # Convert FMP articles
        converted_by_source["fmp"] = []
        for raw in fmp_articles:
            try:
                article = self._convert_fmp_article(raw)
                if article:
                    converted_by_source["fmp"].append(article)
            except Exception as e:
                logger.warning("Failed to convert FMP article", error=str(e))
        
        # Convert Reddit posts (limit based on max_articles)
        converted_by_source["reddit"] = []
        reddit_limit = max_articles
        #2 if max_articles <= 5 else min(100, max_articles // 2)
        for raw in reddit_posts[:reddit_limit]:  # Limit Reddit based on mode
            try:
                article = self._convert_reddit_post(raw)
                if article:
                    converted_by_source["reddit"].append(article)
            except Exception as e:
                logger.warning("Failed to convert Reddit post", error=str(e))
        
        # Convert Finnhub articles
        converted_by_source["finnhub"] = []
        for raw in finnhub_news:
            try:
                article = self._convert_finnhub_article(raw)
                if article:
                    converted_by_source["finnhub"].append(article)
            except Exception as e:
                logger.warning("Failed to convert Finnhub article", error=str(e))
        
        # Convert Alpha Vantage articles
        converted_by_source["alpha_vantage"] = []
        for raw in alpha_news:
            try:
                article = self._convert_alpha_vantage_article(raw)
                if article:
                    converted_by_source["alpha_vantage"].append(article)
            except Exception as e:
                logger.warning("Failed to convert Alpha Vantage article", error=str(e))
        
        # Convert RSS feed articles
        converted_by_source["rss"] = []
        for raw in rss_articles:
            try:
                article = self._convert_rss_article(raw)
                if article:
                    converted_by_source["rss"].append(article)
            except Exception as e:
                logger.warning("Failed to convert RSS article", error=str(e))
        
        # Interleave articles from all sources for diversity
        articles = []
        
        # For very small limits (demo mode), just take from best sources
        if max_articles <= 5:
            # Take 1-2 articles from top sources only
            priority_sources = ["newsapi", "finnhub", "alpha_vantage", "rss", "reddit"]
            for source in priority_sources:
                if source in converted_by_source and len(articles) < max_articles:
                    take = min(1, max_articles - len(articles))
                    articles.extend(converted_by_source[source][:take])
                    if len(articles) >= max_articles:
                        break
        else:
            # Normal interleaving for larger limits
            max_per_source = max_articles // len(converted_by_source) if converted_by_source else max_articles
            
            for source, source_articles in converted_by_source.items():
                # Take proportional share from each source
                articles.extend(source_articles[:max_per_source])
            
            # If we haven't hit max yet, add more from largest sources
            if len(articles) < max_articles:
                remaining = max_articles - len(articles)
                for source, source_articles in sorted(converted_by_source.items(), key=lambda x: len(x[1]), reverse=True):
                    if remaining <= 0:
                        break
                    additional = source_articles[max_per_source:max_per_source + remaining]
                    articles.extend(additional)
                    remaining -= len(additional)
        
        # ENFORCE strict limit - slice to exactly max_articles
        articles = articles[:max_articles]
        
        # Log conversion success rates
        logger.info(
            "Article conversion completed",
            total_converted=len(articles),
            newsapi_fetched=len(newsapi_articles),
            fmp_fetched=len(fmp_articles),
            reddit_fetched=len(reddit_posts),
            finnhub_fetched=len(finnhub_news),
            alpha_fetched=len(alpha_news),
            rss_fetched=len(rss_articles)
        )
        
        # Limit to max_articles
        if len(articles) > max_articles:
            articles = articles[:max_articles]
        
        logger.info(
            "News aggregation completed",
            total=len(articles),
            newsapi=len(newsapi_articles),
            fmp=len(fmp_articles),
            reddit=len(reddit_posts),
            finnhub=len(finnhub_news),
            alpha_vantage=len(alpha_news),
            rss=len(rss_articles)
        )
        
        return articles
    
    def _convert_newsapi_article(self, raw: Dict[str, Any]) -> Optional[Article]:
        """Convert NewsAPI article to Article model"""
        from app.utils.deduplication import hash_article
        
        title = raw.get("title", "")
        content = raw.get("description", "") or raw.get("content", "")
        
        if not title or not content:
            return None
        
        published_at = datetime.fromisoformat(raw["publishedAt"].replace("Z", "+00:00"))
        
        return Article(
            title=title,
            content=content,
            source="newsapi",
            url=raw.get("url"),
            published_at=published_at,
            content_hash=hash_article(title, "newsapi", published_at),
            metadata={
                "author": raw.get("author"),
                "source_name": raw.get("source", {}).get("name")
            }
        )
    
    def _convert_fmp_article(self, raw: Dict[str, Any]) -> Optional[Article]:
        """Convert FMP article to Article model"""
        from app.utils.deduplication import hash_article
        
        title = raw.get("title", "")
        content = raw.get("text", "")
        
        if not title or not content:
            return None
        
        published_at = datetime.fromisoformat(raw["publishedDate"].replace("Z", "+00:00"))
        
        return Article(
            title=title,
            content=content,
            source="fmp",
            url=raw.get("url"),
            published_at=published_at,
            content_hash=hash_article(title, "fmp", published_at),
            metadata={
                "symbol": raw.get("symbol"),
                "site": raw.get("site")
            }
        )
    
    def _convert_reddit_post(self, raw: Dict[str, Any]) -> Optional[Article]:
        """Convert Reddit post to Article model"""
        from app.utils.deduplication import hash_article
        
        title = raw.get("title", "")
        content = raw.get("content", "")
        
        # Reddit posts might have very short content
        if not title or len(title) < 10:
            return None
        
        # Combine title and content
        full_content = f"{title}\n\n{content}" if content else title
        
        published_at = raw.get("created_utc", datetime.utcnow())
        
        return Article(
            title=title,
            content=full_content,
            source="reddit",
            url=raw.get("url"),
            published_at=published_at,
            content_hash=hash_article(title, "reddit", published_at),
            metadata={
                "subreddit": raw.get("subreddit"),
                "score": raw.get("score"),
                "num_comments": raw.get("num_comments"),
                "author": raw.get("author")
            }
        )
    
    def _convert_finnhub_article(self, raw: Dict[str, Any]) -> Optional[Article]:
        """Convert Finnhub article to Article model"""
        from app.utils.deduplication import hash_article
        
        title = raw.get("headline", "")
        content = raw.get("summary", "")
        
        if not title or not content:
            logger.debug("Finnhub article missing fields", has_title=bool(title), has_content=bool(content))
            return None
        
        # Finnhub uses Unix timestamp
        published_ts = raw.get("datetime", 0)
        if published_ts:
            published_at = datetime.fromtimestamp(published_ts)
        else:
            published_at = datetime.utcnow()
        
        return Article(
            title=title,
            content=content,
            source="finnhub",
            url=raw.get("url"),
            published_at=published_at,
            content_hash=hash_article(title, "finnhub", published_at),
            metadata={
                "source_name": raw.get("source"),
                "category": raw.get("category"),
                "related": raw.get("related")  # Related tickers
            }
        )
    
    def _convert_alpha_vantage_article(self, raw: Dict[str, Any]) -> Optional[Article]:
        """Convert Alpha Vantage article to Article model"""
        from app.utils.deduplication import hash_article
        
        title = raw.get("title", "")
        content = raw.get("summary", "")
        
        if not title or not content:
            return None
        
        # Parse timestamp
        time_published = raw.get("time_published", "")
        if time_published:
            try:
                published_at = datetime.strptime(time_published, "%Y%m%dT%H%M%S")
            except:
                published_at = datetime.utcnow()
        else:
            published_at = datetime.utcnow()
        
        return Article(
            title=title,
            content=content,
            source="alpha_vantage",
            url=raw.get("url"),
            published_at=published_at,
            content_hash=hash_article(title, "alpha_vantage", published_at),
            metadata={
                "source_name": raw.get("source"),
                "sentiment_score": raw.get("overall_sentiment_score"),  # Alpha Vantage provides sentiment!
                "sentiment_label": raw.get("overall_sentiment_label"),
                "topics": raw.get("topics", [])
            }
        )
    
    def _convert_rss_article(self, raw: Dict[str, Any]) -> Optional[Article]:
        """Convert RSS article to Article model"""
        from app.utils.deduplication import hash_article
        import time
        
        title = raw.get("title", "")
        content = raw.get("content", "")
        
        if not title or not content:
            return None
        
        # Parse published date from RSS
        published_parsed = raw.get("published")
        if published_parsed:
            try:
                if isinstance(published_parsed, tuple):
                    # struct_time from feedparser
                    published_at = datetime.fromtimestamp(time.mktime(published_parsed))
                else:
                    published_at = datetime.utcnow()
            except:
                published_at = datetime.utcnow()
        else:
            published_at = datetime.utcnow()
        
        return Article(
            title=title,
            content=content,
            source="rss",
            url=raw.get("url"),
            published_at=published_at,
            content_hash=hash_article(title, "rss", published_at),
            metadata={
                "source_name": raw.get("source", "RSS Feed")
            }
        )
    
    async def close(self):
        """Close all client sessions"""
        if hasattr(self.newsapi, 'session') and self.newsapi.session:
            await self.newsapi.session.close()
        
        if hasattr(self.fmp, 'session') and self.fmp.session:
            await self.fmp.session.close()
        
        if hasattr(self.finnhub, 'session') and self.finnhub.session:
            await self.finnhub.session.close()
        
        if hasattr(self.alpha_vantage, 'session') and self.alpha_vantage.session:
            await self.alpha_vantage.session.close()
        
        if hasattr(self.rss, 'session') and self.rss.session:
            await self.rss.session.close()

