"""LangGraph workflow definition for the market monitoring system."""

from typing import Literal
from langgraph.graph import StateGraph, END
from src.models.state import GraphState
from src.agents import (
    scraper_agent,
    classifier_agent,
    earnings_agent,
    risk_agent,
    market_reaction_agent,
    alert_agent,
    communication_agent
)
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def route_after_scraper(state: GraphState) -> Literal["classifier", "end"]:
    """Route after scraper based on whether announcements were found."""
    if state.get("announcements"):
        return "classifier"
    return "end"


def route_after_classifier(state: GraphState) -> Literal["earnings", "risk"]:
    """Route after classifier based on event types."""
    classified_events = state.get("classified_events", [])
    
    # Check if any earnings announcements exist
    has_earnings = any(
        e.get("event_type") in ["quarterly_results", "annual_results"]
        for e in classified_events
    )
    
    if has_earnings:
        return "earnings"
    return "risk"


def route_after_earnings(state: GraphState) -> Literal["risk"]:
    """Always proceed to risk analysis after earnings extraction."""
    return "risk"


def route_after_risk(state: GraphState) -> Literal["market_reaction"]:
    """Always proceed to market reaction after risk analysis."""
    return "market_reaction"


def route_after_market_reaction(state: GraphState) -> Literal["alert"]:
    """Always proceed to alert generation after market analysis."""
    return "alert"


def route_after_alert(state: GraphState) -> Literal["communication", "end"]:
    """Route after alert based on whether there are alerts to send."""
    alerts = state.get("alerts", [])
    
    if alerts:
        return "communication"
    return "end"


def route_after_communication(state: GraphState) -> Literal["end"]:
    """Always end after communication."""
    return "end"


def create_market_monitor_graph():
    """
    Creates the LangGraph workflow for market monitoring.
    
    Workflow:
    1. Scraper Agent: Fetches announcements from NSE
    2. Classifier Agent: Classifies event types and importance
    3. Earnings Agent: Extracts financial metrics (conditional)
    4. Risk Agent: Analyzes portfolio impact
    5. Market Reaction Agent: Fetches price data and reactions
    6. Alert Agent: Decides which notifications to send
    7. Communication Agent: Sends personalized notifications
    
    Returns:
        Compiled StateGraph ready for execution
    """
    
    # Create the graph
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("scraper", scraper_agent)
    workflow.add_node("classifier", classifier_agent)
    workflow.add_node("earnings", earnings_agent)
    workflow.add_node("risk", risk_agent)
    workflow.add_node("market_reaction", market_reaction_agent)
    workflow.add_node("alert", alert_agent)
    workflow.add_node("communication", communication_agent)
    
    # Set entry point
    workflow.set_entry_point("scraper")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "scraper",
        route_after_scraper,
        {
            "classifier": "classifier",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "classifier",
        route_after_classifier,
        {
            "earnings": "earnings",
            "risk": "risk"
        }
    )
    
    workflow.add_conditional_edges(
        "earnings",
        route_after_earnings,
        {
            "risk": "risk"
        }
    )
    
    workflow.add_conditional_edges(
        "risk",
        route_after_risk,
        {
            "market_reaction": "market_reaction"
        }
    )
    
    workflow.add_conditional_edges(
        "market_reaction",
        route_after_market_reaction,
        {
            "alert": "alert"
        }
    )
    
    workflow.add_conditional_edges(
        "alert",
        route_after_alert,
        {
            "communication": "communication",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "communication",
        route_after_communication,
        {
            "end": END
        }
    )
    
    # Compile the graph
    app = workflow.compile()
    
    logger.info("Market Monitor workflow graph created successfully")
    
    return app
