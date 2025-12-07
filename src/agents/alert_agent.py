"""Alert Agent - Decides which notifications to send based on urgency and impact."""

from typing import Dict, Any, List
from langchain_core.messages import AIMessage
from src.models.state import GraphState
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def alert_agent(state: GraphState) -> Dict[str, Any]:
    """
    Decides which alerts to generate based on:
    - Portfolio impact severity
    - Market reaction intensity
    - Event importance
    - User preferences (would be loaded from DB in production)
    """
    logger.info("Alert Agent: Generating alerts")
    
    portfolio_impacts = state.get("portfolio_impact", [])
    market_data = state.get("market_data", {})
    classified_events = state.get("classified_events", [])
    
    alerts = []
    
    # Process each portfolio impact
    for impact in portfolio_impacts:
        symbol = impact["symbol"]
        urgency = impact.get("alert_urgency", "normal")
        impact_level = impact.get("impact_level", "low")
        
        # Skip negligible impacts
        if impact_level == "none" or urgency == "low":
            continue
        
        # Get corresponding event
        event = next((e for e in classified_events if e.get("symbol") == symbol), None)
        if not event:
            continue
        
        # Get market reaction
        market = market_data.get(symbol, {})
        
        # Enhance alert based on market reaction
        enhanced_urgency = urgency
        if market.get("sentiment") == "negative" and impact_level in ["high", "medium"]:
            # Upgrade urgency if negative market reaction
            if urgency == "normal":
                enhanced_urgency = "high"
            elif urgency == "high":
                enhanced_urgency = "immediate"
        
        alert = {
            "user_id": impact["user_id"],
            "symbol": symbol,
            "urgency": enhanced_urgency,
            "impact_level": impact_level,
            "event_type": event.get("event_type"),
            "event_importance": event.get("importance"),
            "title": event.get("title"),
            "impact_description": impact.get("impact_description"),
            "recommended_action": impact.get("recommended_action"),
            "market_sentiment": market.get("sentiment", "unknown"),
            "price_change": market.get("price_change_percent", 0),
            "should_notify": True,
            "notification_channels": determine_channels(enhanced_urgency)
        }
        
        alerts.append(alert)
        logger.info(f"Alert created for {impact['user_id']}/{symbol}: {enhanced_urgency} urgency")
    
    # Also create alerts for high-importance events even if user doesn't hold them
    # (for watchlist feature in future)
    
    message = AIMessage(
        content=f"Generated {len(alerts)} alerts. "
                f"Immediate: {sum(1 for a in alerts if a['urgency'] == 'immediate')}, "
                f"High: {sum(1 for a in alerts if a['urgency'] == 'high')}"
    )
    
    return {
        "alerts": alerts,
        "messages": state["messages"] + [message],
        "next_step": "communication"
    }


def determine_channels(urgency: str) -> List[str]:
    """Determine which notification channels to use based on urgency."""
    if urgency == "immediate":
        return ["email", "sms", "push"]  # All channels
    elif urgency == "high":
        return ["email", "push"]
    else:
        return ["email"]  # Normal urgency
