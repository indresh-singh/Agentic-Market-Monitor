"""Agent nodes for the market monitoring workflow."""

from src.agents.scraper_agent import scraper_agent
from src.agents.classifier_agent import classifier_agent
from src.agents.earnings_agent import earnings_agent
from src.agents.risk_agent import risk_agent
from src.agents.market_reaction_agent import market_reaction_agent
from src.agents.alert_agent import alert_agent
from src.agents.communication_agent import communication_agent

__all__ = [
    "scraper_agent",
    "classifier_agent",
    "earnings_agent",
    "risk_agent",
    "market_reaction_agent",
    "alert_agent",
    "communication_agent",
]
