"""
Agent 11: Report Generator
Formats insights for multiple output formats (JSON, Markdown, Table)
"""

from typing import Dict, List, Any
from datetime import datetime
import structlog

from app.database.models import MarketReport, MarketNarrative
from app.database.mongo import get_collection

logger = structlog.get_logger()


class ReportGeneratorAgent:
    """Agent for generating final reports"""
    
    async def execute(self, state: Dict) -> Dict:
        """
        Generate final market report in multiple formats.
        
        Args:
            state: Complete state with all analysis results
            
        Returns:
            Updated state with 'final_report' key
        """
        logger.info("Starting report generator agent")

        try:
            # Extract data from state
            market_narrative = state.get("market_narrative")
            sector_insights = state.get("scored_sector_insights", [])
            aggregated = state.get("aggregated_insights")
            metadata = state.get("metadata", {})

            # Get run_id from metadata
            run_id = metadata.get("run_id")

            logger.info("Report generator received data",
                       has_market_narrative=bool(market_narrative),
                       has_aggregated=bool(aggregated),
                       sector_insights_count=len(sector_insights))

            # Extract stock insights from aggregated
            if aggregated:
                high_conf = aggregated.get("high_confidence", [])
                emerging = aggregated.get("emerging_themes", [])
                watchlist = aggregated.get("watchlist", [])

                # Combine all tiers and take top 10 for dashboard (prioritize high_conf, then emerging, then watchlist)
                all_insights = high_conf + emerging + watchlist
                top_stock_insights = all_insights[:10]

                # Extract original insights and merge scored fields
                stock_insights_list = []
                for s in top_stock_insights:
                    original = s.get("original_insight")
                    if original:
                        # Create a copy and merge scored fields
                        insight = original.copy() if isinstance(original, dict) else {}
                        insight["final_confidence"] = s.get("final_confidence")
                        insight["final_sentiment"] = s.get("final_sentiment")
                        stock_insights_list.append(insight)
            else:
                stock_insights_list = []
            
            # Extract sector insights and merge scored fields
            sector_insights_list = []
            for s in sector_insights:
                original = s.get("original_insight")
                if original:
                    # Create a copy and merge scored fields
                    insight = original.copy() if isinstance(original, dict) else {}
                    insight["final_confidence"] = s.get("final_confidence")
                    insight["final_sentiment"] = s.get("final_sentiment")
                    sector_insights_list.append(insight)

            # Check if we have any data to report
            has_data = bool(stock_insights_list or sector_insights_list)

            # Create a report even with no insights to track the analysis run
            if not has_data:
                logger.warning("No insights available - creating empty report to track analysis run", run_id=run_id)

                # Determine the reason for no insights
                no_data_reason = "No actionable insights were generated from this analysis run."
                if not state.get("articles"):
                    no_data_reason = "No news articles were fetched during this analysis run."
                elif not state.get("entities"):
                    no_data_reason = "No valid entities or tickers were extracted from the fetched articles."
                elif not state.get("stock_data"):
                    no_data_reason = "No market data was available for the identified tickers."
                else:
                    no_data_reason = "The analysis completed but did not generate actionable insights. This may be due to insufficient data or confidence thresholds not being met."

                # Set defaults for empty report
                market_narrative = MarketNarrative(
                    market_regime="uncertain",
                    market_breadth=0.5,
                    dominant_themes=[],
                    sector_rankings=[],
                    cross_sector_correlations={},
                    narrative_summary=no_data_reason
                )

                # Add status to metadata
                metadata["analysis_status"] = "empty"
                metadata["no_data_reason"] = no_data_reason
            elif not market_narrative:
                # Use fallback narrative if missing
                logger.warning("No market narrative available - using fallback values")
                market_narrative = MarketNarrative(
                    market_regime="uncertain",
                    market_breadth=0.5,
                    dominant_themes=[],
                    sector_rankings=[],
                    cross_sector_correlations={},
                    narrative_summary="Market narrative could not be generated for this analysis run."
                )

            # Convert MarketNarrative object to dict if needed (for empty reports)
            if hasattr(market_narrative, 'model_dump'):
                # It's a Pydantic model, convert to dict
                market_narrative_dict = market_narrative.model_dump()
            else:
                # It's already a dict
                market_narrative_dict = market_narrative

            # Generate report table
            report_table = self._generate_report_table(stock_insights_list, sector_insights_list)

            # Generate markdown report
            markdown_report = self._generate_markdown(
                market_narrative=market_narrative_dict,
                sector_insights=sector_insights_list,
                stock_insights=stock_insights_list,
                metadata=metadata
            )

            # Create report ID
            report_date = datetime.utcnow()
            report_id = f"report_{report_date.strftime('%Y-%m-%d_%H-%M-%S')}"

            # Create MarketReport object
            report = MarketReport(
                report_id=report_id,
                report_date=report_date,
                run_id=run_id,  # Include run_id in report
                market_narrative=market_narrative,
                sector_summary=sector_insights_list,
                top_stock_insights=stock_insights_list,
                report_table=report_table,
                markdown_report=markdown_report,
                metadata=metadata
            )
            
            # Store report in database
            report_dict = report.model_dump(exclude={"id"})
            reports_collection = get_collection("market_reports")
            
            try:
                logger.info("Attempting to store report in database",
                           report_id=report_id,
                           run_id=run_id,
                           report_date=report_date.isoformat())
                result = await reports_collection.insert_one(report_dict)
                report_dict["id"] = str(result.inserted_id)
                logger.info("Report successfully stored in database",
                           report_id=report_id,
                           run_id=run_id,
                           mongodb_id=str(result.inserted_id),
                           report_date=report_date.isoformat(),
                           has_data=has_data)
            except Exception as e:
                logger.error("Failed to store report in database",
                           error=str(e),
                           report_id=report_id,
                           exc_info=True)
            
            state["final_report"] = report_dict
            
            logger.info("Report generation complete", report_id=report_id)
            
            return state
            
        except Exception as e:
            logger.error("Report generator failed", error=str(e), exc_info=True)
            state["final_report"] = None
            state["errors"] = state.get("errors", [])
            state["errors"].append({
                "agent": "ReportGeneratorAgent",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            })
            return state
    
    def _generate_report_table(
        self,
        stock_insights: List[Dict],
        sector_insights: List[Dict]
    ) -> List[Dict[str, Any]]:
        """Generate tabular report format"""
        table = []
        
        # Add stock insights to table
        for insight in stock_insights:
            sentiment_label = self._sentiment_to_label(
                insight.get("final_sentiment", insight.get("sentiment", 0))
            )
            
            table.append({
                "ticker": insight.get("ticker", ""),
                "sector": insight.get("sector", ""),
                "catalyst": insight.get("catalyst", "")[:100],
                "reasoning": insight.get("reasoning", "")[:200],
                "sentiment": sentiment_label,
                "confidence": round(
                    insight.get("final_confidence", insight.get("micro_confidence", 0)),
                    2
                ),
                "type": "stock"
            })
        
        return table
    
    def _sentiment_to_label(self, sentiment: float) -> str:
        """Convert sentiment score to label"""
        if sentiment > 0.5:
            return "🟢 Bullish"
        elif sentiment > 0.2:
            return "🟢 Positive"
        elif sentiment > -0.2:
            return "⚪ Neutral"
        elif sentiment > -0.5:
            return "🔴 Negative"
        else:
            return "🔴 Bearish"
    
    def _generate_markdown(
        self,
        market_narrative: Dict,
        sector_insights: List[Dict],
        stock_insights: List[Dict],
        metadata: Dict
    ) -> str:
        """Generate markdown formatted report"""
        
        report_date = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        
        md = f"""# Market Analysis Report
**Generated**: {report_date}

---

## 📊 Market Overview

**Market Regime**: {market_narrative.get('market_regime', 'Unknown').upper()}

**Market Breadth**: {market_narrative.get('market_breadth', 0):.1%} sectors positive

### Key Themes
{self._format_list(market_narrative.get('dominant_themes', []))}

### Market Narrative

{market_narrative.get('narrative_summary', 'No narrative available.')}

---

## 🏢 Sector Performance

"""
        
        # Add sector rankings
        sector_rankings = market_narrative.get("sector_rankings", [])
        if sector_rankings:
            md += "| Rank | Sector | Sentiment | Outlook |\n"
            md += "|------|--------|-----------|----------|\n"
            
            for ranking in sector_rankings[:10]:
                sector_name = ranking.get("sector", "Unknown")
                sentiment = ranking.get("sentiment", 0)
                rank = ranking.get("rank", "-")
                
                # Find matching sector insight for outlook
                outlook = "Unknown"
                for si in sector_insights:
                    if si.get("sector") == sector_name:
                        outlook = si.get("sector_outlook", "Unknown").capitalize()
                        break
                
                md += f"| {rank} | {sector_name} | {sentiment:.2f} | {outlook} |\n"
        
        md += "\n---\n\n## 📈 Top Stock Insights\n\n"
        
        # Add top stock insights
        for i, insight in enumerate(stock_insights[:10], 1):
            ticker = insight.get("ticker", "N/A")
            sector = insight.get("sector", "N/A")
            catalyst = insight.get("catalyst", "N/A")
            reasoning = insight.get("reasoning", "N/A")
            sentiment = insight.get("final_sentiment", insight.get("sentiment", 0))
            confidence = insight.get("final_confidence", insight.get("micro_confidence", 0))
            
            sentiment_label = self._sentiment_to_label(sentiment)
            
            md += f"""### {i}. {ticker} ({sector})

**Catalyst**: {catalyst}

**Analysis**: {reasoning}

**Sentiment**: {sentiment_label} | **Confidence**: {confidence:.0%}

---

"""
        
        # Add metadata footer
        md += f"""
## 📝 Report Metadata

- **Articles Processed**: {metadata.get('articles_fetched', 0)}
- **Tickers Analyzed**: {metadata.get('tickers_classified', 0)}
- **Sectors Covered**: {metadata.get('sectors_mapped', 0)}
- **High Confidence Insights**: {metadata.get('high_confidence_insights', 0)}

---

*Generated by Market Analyst AI System*
"""
        
        return md
    
    def _format_list(self, items: List[str]) -> str:
        """Format list items as markdown bullet points"""
        if not items:
            return "- None"
        return "\n".join(f"- {item}" for item in items)


async def report_generator_node(state: Dict) -> Dict:
    """LangGraph node function"""
    agent = ReportGeneratorAgent()
    return await agent.execute(state)

