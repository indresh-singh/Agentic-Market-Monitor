"""Scraper Agent - Fetches announcements from NSE and other sources."""

from typing import Dict, Any
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage
from src.models.state import GraphState
from src.tools.nse_scraper import fetch_nse_announcements
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def scraper_agent(state: GraphState) -> Dict[str, Any]:
    """
    Scrapes latest announcements from NSE and other sources.
    
    Args:
        state: Current graph state
        
    Returns:
        Updated state with new announcements
    """
    logger.info("Scraper Agent: Fetching announcements")
    
    try:
        # Fetch announcements from NSE
        announcements = fetch_nse_announcements()
        
        logger.info(f"Scraper Agent: Found {len(announcements)} new announcements")
        
        # Add message to conversation
        message = AIMessage(
            content=f"Scraped {len(announcements)} announcements from NSE at {datetime.now().strftime('%H:%M:%S')}"
        )
        
        return {
            "announcements": announcements,
            "messages": state["messages"] + [message],
            "next_step": "classifier" if announcements else "end"
        }
        
    except Exception as e:
        logger.error(f"Scraper Agent error: {e}", exc_info=True)
        return {
            "errors": state.get("errors", []) + [f"Scraper error: {str(e)}"],
            "next_step": "end"
        }
