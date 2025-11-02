"""Deduplication utilities for articles and insights"""

import hashlib
from datetime import datetime
from typing import Any, Dict, List
from thefuzz import fuzz
import structlog

logger = structlog.get_logger()


def hash_article(title: str, source: str, published_at: datetime) -> str:
    """
    Generate unique hash for article to detect duplicates.
    Uses title + source + date (ignoring time for same-day dedup).
    
    Args:
        title: Article title
        source: Source identifier
        published_at: Publication timestamp
        
    Returns:
        SHA256 hash string
    """
    # Normalize title (lowercase, remove extra spaces)
    normalized_title = " ".join(title.lower().split())
    
    # Use date only (ignore time)
    date_str = published_at.strftime("%Y-%m-%d")
    
    # Create hash input
    hash_input = f"{normalized_title}|{source.lower()}|{date_str}"
    
    # Generate SHA256 hash
    return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()


def hash_content(content: str) -> str:
    """Generate hash for article content"""
    normalized_content = " ".join(content.lower().split())
    return hashlib.sha256(normalized_content.encode('utf-8')).hexdigest()


def compute_similarity(text1: str, text2: str) -> float:
    """
    Compute semantic similarity between two texts.
    Uses fuzzy string matching (simple approach).
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        Similarity score (0.0 to 1.0)
    """
    if not text1 or not text2:
        return 0.0
    
    # Normalize texts
    text1_norm = " ".join(text1.lower().split())
    text2_norm = " ".join(text2.lower().split())
    
    # Use token sort ratio for better fuzzy matching
    similarity = fuzz.token_sort_ratio(text1_norm, text2_norm) / 100.0
    
    return similarity


def are_articles_duplicate(article1: Dict[str, Any], article2: Dict[str, Any]) -> bool:
    """
    Check if two articles are duplicates based on multiple criteria.
    
    Args:
        article1: First article dict with title, content, source
        article2: Second article dict with title, content, source
        
    Returns:
        True if articles are duplicates
    """
    # Check title similarity
    title_similarity = compute_similarity(
        article1.get("title", ""),
        article2.get("title", "")
    )
    
    # High title similarity = likely duplicate
    if title_similarity > 0.9:
        logger.debug(
            "Duplicate articles detected (title match)",
            title1=article1.get("title", "")[:50],
            title2=article2.get("title", "")[:50],
            similarity=title_similarity
        )
        return True
    
    # Check content similarity if titles are somewhat similar
    if title_similarity > 0.7:
        # Compare first 500 chars of content for efficiency
        content1 = article1.get("content", "")[:500]
        content2 = article2.get("content", "")[:500]
        
        content_similarity = compute_similarity(content1, content2)
        
        if content_similarity > 0.85:
            logger.debug(
                "Duplicate articles detected (content match)",
                title1=article1.get("title", "")[:50],
                content_similarity=content_similarity
            )
            return True
    
    return False


def deduplicate_articles(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Remove duplicate articles from list.
    Keeps the article from the most credible source or the earliest published.
    
    Args:
        articles: List of article dicts
        
    Returns:
        Deduplicated list of articles
    """
    if not articles:
        return []
    
    # Source credibility ranking
    source_priority = {
        "bloomberg": 5,
        "reuters": 4,
        "wsj": 4,
        "ft": 3,
        "fmp": 3,
        "cnbc": 2,
        "yahoo": 1,
        "reddit": 0,
    }
    
    def get_source_priority(article: Dict[str, Any]) -> int:
        source = article.get("source", "").lower()
        for key, priority in source_priority.items():
            if key in source:
                return priority
        return 0
    
    unique_articles = []
    seen_hashes = set()
    
    # Sort by source priority (descending) then by publication date (descending)
    sorted_articles = sorted(
        articles,
        key=lambda x: (
            -get_source_priority(x),
            -(x.get("published_at", datetime.min).timestamp() if isinstance(x.get("published_at"), datetime) else 0)
        )
    )
    
    for article in sorted_articles:
        # Check hash-based dedup
        article_hash = hash_article(
            article.get("title", ""),
            article.get("source", ""),
            article.get("published_at", datetime.utcnow())
        )
        
        if article_hash in seen_hashes:
            continue
        
        # Check similarity-based dedup
        is_duplicate = False
        for unique_article in unique_articles:
            if are_articles_duplicate(article, unique_article):
                is_duplicate = True
                break
        
        if not is_duplicate:
            unique_articles.append(article)
            seen_hashes.add(article_hash)
    
    original_count = len(articles)
    unique_count = len(unique_articles)
    
    if original_count > unique_count:
        logger.info(
            "Deduplicated articles",
            original=original_count,
            unique=unique_count,
            removed=original_count - unique_count
        )
    
    return unique_articles


def deduplicate_insights(insights: List[Dict[str, Any]], similarity_threshold: float = 0.9) -> List[Dict[str, Any]]:
    """
    Remove duplicate insights based on semantic similarity.
    Keeps insight with higher confidence score.
    
    Args:
        insights: List of insight dicts with 'reasoning' and 'confidence' fields
        similarity_threshold: Threshold for considering insights as duplicates
        
    Returns:
        Deduplicated list of insights
    """
    if not insights:
        return []
    
    # Sort by confidence (descending) so we keep higher confidence versions
    sorted_insights = sorted(
        insights,
        key=lambda x: -x.get("confidence", x.get("micro_confidence", x.get("macro_confidence", 0)))
    )
    
    unique_insights = []
    
    for insight in sorted_insights:
        reasoning = insight.get("reasoning", insight.get("catalyst", ""))
        
        # Check against existing unique insights
        is_duplicate = False
        for unique_insight in unique_insights:
            unique_reasoning = unique_insight.get("reasoning", unique_insight.get("catalyst", ""))
            
            # Check if same ticker/sector
            same_entity = (
                insight.get("ticker") == unique_insight.get("ticker") or
                insight.get("sector") == unique_insight.get("sector")
            )
            
            if same_entity:
                similarity = compute_similarity(reasoning, unique_reasoning)
                
                if similarity >= similarity_threshold:
                    logger.debug(
                        "Duplicate insight detected",
                        entity=insight.get("ticker") or insight.get("sector"),
                        similarity=similarity
                    )
                    is_duplicate = True
                    break
        
        if not is_duplicate:
            unique_insights.append(insight)
    
    original_count = len(insights)
    unique_count = len(unique_insights)
    
    if original_count > unique_count:
        logger.info(
            "Deduplicated insights",
            original=original_count,
            unique=unique_count,
            removed=original_count - unique_count
        )
    
    return unique_insights


def merge_similar_insights(insights: List[Dict[str, Any]], similarity_threshold: float = 0.75) -> List[Dict[str, Any]]:
    """
    Merge similar (but not identical) insights by combining their reasoning and boosting confidence.
    
    Args:
        insights: List of insights
        similarity_threshold: Threshold for merging (lower than dedup threshold)
        
    Returns:
        List of merged insights
    """
    if len(insights) < 2:
        return insights
    
    merged = []
    used_indices = set()
    
    for i, insight1 in enumerate(insights):
        if i in used_indices:
            continue
        
        similar_group = [insight1]
        used_indices.add(i)
        
        for j, insight2 in enumerate(insights[i + 1:], start=i + 1):
            if j in used_indices:
                continue
            
            # Check if same entity
            same_entity = (
                insight1.get("ticker") == insight2.get("ticker") or
                insight1.get("sector") == insight2.get("sector")
            )
            
            if same_entity:
                reasoning1 = insight1.get("reasoning", insight1.get("catalyst", ""))
                reasoning2 = insight2.get("reasoning", insight2.get("catalyst", ""))
                
                similarity = compute_similarity(reasoning1, reasoning2)
                
                if similarity >= similarity_threshold:
                    similar_group.append(insight2)
                    used_indices.add(j)
        
        # Merge if we found similar insights
        if len(similar_group) > 1:
            merged_insight = _merge_insight_group(similar_group)
            merged.append(merged_insight)
        else:
            merged.append(insight1)
    
    return merged


def _merge_insight_group(insights: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Merge a group of similar insights into one"""
    # Use the highest confidence insight as base
    base_insight = max(
        insights,
        key=lambda x: x.get("confidence", x.get("micro_confidence", x.get("macro_confidence", 0)))
    )
    
    # Calculate boosted confidence from multiple sources
    confidences = [
        x.get("confidence", x.get("micro_confidence", x.get("macro_confidence", 0)))
        for x in insights
    ]
    avg_confidence = sum(confidences) / len(confidences)
    boost_factor = min(1.2, 1.0 + (len(insights) - 1) * 0.1)  # Max 20% boost
    boosted_confidence = min(1.0, avg_confidence * boost_factor)
    
    # Update confidence
    if "confidence" in base_insight:
        base_insight["confidence"] = boosted_confidence
    elif "micro_confidence" in base_insight:
        base_insight["micro_confidence"] = boosted_confidence
    elif "macro_confidence" in base_insight:
        base_insight["macro_confidence"] = boosted_confidence
    
    # Merge supporting articles
    all_articles = []
    for insight in insights:
        all_articles.extend(insight.get("supporting_articles", []))
    base_insight["supporting_articles"] = list(set(all_articles))
    
    logger.debug(
        "Merged similar insights",
        count=len(insights),
        boosted_confidence=boosted_confidence
    )
    
    return base_insight

