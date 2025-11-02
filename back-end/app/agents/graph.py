"""
LangGraph workflow orchestrating all agents
"""

from typing import Any, Dict, TypedDict
from datetime import datetime
import structlog

from langgraph.graph import StateGraph, END

from app.agents.news_fetcher import news_fetcher_node
from app.agents.entity_extractor import entity_extractor_node
from app.agents.sector_classifier import sector_classifier_node
from app.agents.sector_mapper import sector_mapper_node
from app.agents.stock_data import stock_data_node
from app.agents.stock_analyst import stock_analyst_node
from app.agents.sector_analyst import sector_analyst_node
from app.agents.market_fusion import market_fusion_node
from app.agents.sentiment_scorer import sentiment_scorer_node
from app.agents.insight_aggregator import insight_aggregator_node
from app.agents.report_generator import report_generator_node

logger = structlog.get_logger()


class AnalysisState(TypedDict, total=False):
    """State schema for analysis workflow"""
    # Raw data
    articles: list
    entities: list
    
    # Classifications
    sector_classifications: list
    sector_mappings: list
    
    # Market data
    stock_data: dict
    
    # Insights
    stock_insights: list
    sector_insights: list
    
    # Scored insights
    scored_stock_insights: list
    scored_sector_insights: list
    
    # Aggregated
    aggregated_insights: dict
    
    # Final outputs
    market_narrative: dict
    final_report: dict
    
    # Metadata & errors
    metadata: dict
    errors: list


def should_continue_after_news(state: AnalysisState) -> str:
    """Decide whether to continue after news fetching"""
    articles = state.get("articles", [])
    
    if not articles:
        logger.warning("No articles fetched, ending pipeline")
        return "end"
    
    return "continue"


def should_continue_after_entities(state: AnalysisState) -> str:
    """Decide whether to continue after entity extraction"""
    entities = state.get("entities", [])
    
    if not entities:
        logger.warning("No entities extracted, ending pipeline")
        return "end"
    
    return "continue"


def build_analysis_graph() -> StateGraph:
    """Build the complete analysis workflow graph"""
    
    workflow = StateGraph(AnalysisState)
    
    # Add all nodes
    workflow.add_node("news_fetcher", news_fetcher_node)
    workflow.add_node("entity_extractor", entity_extractor_node)
    workflow.add_node("sector_classifier", sector_classifier_node)
    workflow.add_node("sector_mapper", sector_mapper_node)
    workflow.add_node("stock_data", stock_data_node)
    workflow.add_node("stock_analyst", stock_analyst_node)
    workflow.add_node("sector_analyst", sector_analyst_node)
    workflow.add_node("market_fusion", market_fusion_node)
    workflow.add_node("sentiment_scorer", sentiment_scorer_node)
    workflow.add_node("insight_aggregator", insight_aggregator_node)
    workflow.add_node("report_generator", report_generator_node)
    
    # Define workflow edges
    workflow.set_entry_point("news_fetcher")
    
    # Conditional routing after news fetcher
    workflow.add_conditional_edges(
        "news_fetcher",
        should_continue_after_news,
        {
            "continue": "entity_extractor",
            "end": END
        }
    )
    
    # Conditional routing after entity extractor
    workflow.add_conditional_edges(
        "entity_extractor",
        should_continue_after_entities,
        {
            "continue": "sector_classifier",
            "end": END
        }
    )
    
    # Linear flow for classification and mapping
    workflow.add_edge("sector_classifier", "sector_mapper")
    workflow.add_edge("sector_mapper", "stock_data")
    workflow.add_edge("stock_data", "stock_analyst")
    
    # Score stocks immediately after analysis for quality control
    workflow.add_edge("stock_analyst", "sentiment_scorer")
    
    # Use quality-scored insights for sector and market analysis
    workflow.add_edge("sentiment_scorer", "sector_analyst")
    workflow.add_edge("sector_analyst", "market_fusion")
    
    # Final aggregation and report
    workflow.add_edge("market_fusion", "insight_aggregator")
    workflow.add_edge("insight_aggregator", "report_generator")
    workflow.add_edge("report_generator", END)
    
    return workflow


def get_compiled_graph():
    """Get compiled workflow graph"""
    graph = build_analysis_graph()
    return graph.compile()


async def run_analysis(
    initial_state: Dict[str, Any] = None,
    mode: str = "demo"
) -> Dict[str, Any]:
    """
    Run the complete market analysis pipeline.
    
    Args:
        initial_state: Optional initial state dictionary
        mode: Analysis mode - "demo" (30s), "quick" (1-2 min), "standard" (5-10 min), "deep" (15-30 min)
        
    Returns:
        Final state after all agents complete
    """
    from app.models.analysis_config import get_analysis_config
    
    # Get configuration for this mode
    config = get_analysis_config(mode)

    # Generate unique run_id at the beginning of the workflow
    run_id = datetime.utcnow().strftime("run_%Y%m%d_%H%M%S")

    logger.info(
        "Starting market analysis workflow",
        mode=mode,
        run_id=run_id,
        max_articles=config.max_articles,
        max_stocks=config.max_stocks_to_analyze
    )

    if initial_state is None:
        initial_state = {
            "metadata": {
                "run_id": run_id,  # Add run_id at workflow start
                "analysis_mode": mode,
                "max_articles": config.max_articles,
                "max_stocks_to_analyze": config.max_stocks_to_analyze
            },
            "errors": [],
            "analysis_config": config.model_dump()
        }
    else:
        # Add config to existing state
        initial_state["analysis_config"] = config.model_dump()
        initial_state.setdefault("metadata", {}).update({
            "run_id": run_id,  # Add run_id at workflow start
            "analysis_mode": mode,
            "max_articles": config.max_articles
        })
    
    try:
        # Get compiled graph
        app = get_compiled_graph()
        
        # Run workflow
        final_state = await app.ainvoke(initial_state)
        
        logger.info(
            "Market analysis workflow completed successfully",
            mode=mode,
            articles_processed=len(final_state.get("articles", [])),
            insights_generated=len(final_state.get("stock_insights", []))
        )
        
        return final_state
        
    except Exception as e:
        logger.error("Market analysis workflow failed", error=str(e), exc_info=True)
        raise

