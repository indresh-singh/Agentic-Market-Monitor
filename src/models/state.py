"""Graph state definition for LangGraph workflow."""

from typing import TypedDict, List, Dict, Any, Optional
from datetime import datetime
from langchain_core.messages import BaseMessage


class GraphState(TypedDict):
    """State schema for the market monitoring graph."""
    
    # Timestamp of current execution
    timestamp: datetime
    
    # Message history for agent communication
    messages: List[BaseMessage]
    
    # Raw announcements from scraper
    announcements: List[Dict[str, Any]]
    
    # Classified events with metadata
    classified_events: List[Dict[str, Any]]
    
    # Extracted financial metrics
    extracted_metrics: Dict[str, Any]
    
    # Portfolio impact analysis
    portfolio_impact: List[Dict[str, Any]]
    
    # Market reaction data
    market_data: Dict[str, Any]
    
    # Generated alerts
    alerts: List[Dict[str, Any]]
    
    # Notifications to be sent
    notifications: List[Dict[str, Any]]
    
    # Control flow
    next_step: Optional[str]
    
    # Error tracking
    errors: Optional[List[str]]
