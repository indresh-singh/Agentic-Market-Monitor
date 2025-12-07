"""Market Reaction Agent - Fetches and analyzes market price reactions."""

from typing import Dict, Any
from datetime import datetime, timedelta
from langchain_core.messages import AIMessage
from src.models.state import GraphState
from src.tools.price_fetcher import get_current_price, get_price_history
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def market_reaction_agent(state: GraphState) -> Dict[str, Any]:
    """
    Fetches market data and analyzes price reactions to announcements.
    
    This agent can:
    - Get current price and volume
    - Compare to pre-announcement levels
    - Detect unusual price movements
    - Monitor reactions over time
    """
    logger.info("Market Reaction Agent: Analyzing market reactions")
    
    classified_events = state.get("classified_events", [])
    
    if not classified_events:
        return {"next_step": "alert"}
    
    market_data = {}
    
    for event in classified_events:
        symbol = event.get("symbol")
        
        try:
            # Get current price data
            current_data = get_current_price(symbol)
            
            if current_data:
                # Analyze price movement
                price_change_pct = current_data.get("price_change_percent", 0)
                volume_change = current_data.get("volume_change_percent", 0)
                
                # Determine sentiment
                sentiment = "neutral"
                if abs(price_change_pct) > 3:
                    sentiment = "positive" if price_change_pct > 0 else "negative"
                elif abs(price_change_pct) > 1:
                    sentiment = "slightly_positive" if price_change_pct > 0 else "slightly_negative"
                
                # Check for unusual activity
                unusual_volume = abs(volume_change) > 50
                
                market_data[symbol] = {
                    **current_data,
                    "sentiment": sentiment,
                    "unusual_volume": unusual_volume,
                    "analysis": f"Price {'up' if price_change_pct > 0 else 'down'} {abs(price_change_pct):.2f}%, "
                               f"Volume {'surge' if volume_change > 0 else 'decline'} {abs(volume_change):.1f}%"
                }
                
                logger.info(f"Market reaction for {symbol}: {sentiment}, "
                           f"price change: {price_change_pct:.2f}%")
        
        except Exception as e:
            logger.error(f"Market data fetch error for {symbol}: {e}")
    
    message = AIMessage(
        content=f"Analyzed market reactions for {len(market_data)} stocks"
    )
    
    return {
        "market_data": market_data,
        "messages": state["messages"] + [message],
        "next_step": "alert"
    }
