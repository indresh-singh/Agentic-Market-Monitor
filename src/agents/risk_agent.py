"""Risk Agent - Analyzes portfolio impact and risk exposure."""

from typing import Dict, Any, List
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.models.state import GraphState
from src.tools.portfolio_checker import get_user_portfolios, check_holding
from src.utils.logger import setup_logger
import json

logger = setup_logger(__name__)


RISK_ANALYSIS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a portfolio risk analyst. Analyze how announcements impact user holdings.

Consider:
- Event severity (negative earnings, downgrades are high risk)
- Position size in portfolio
- Stock fundamentals
- Sector correlation

Determine:
- Impact level: high/medium/low/none
- Alert urgency: immediate/high/normal/low
- Recommended action: hold/review/consider_exit/monitor

Return JSON only."""),
    ("human", """Analyze portfolio impact:

Announcement:
Symbol: {symbol}
Event Type: {event_type}
Importance: {importance}
Key Points: {key_points}

Earnings Metrics (if available):
{metrics}

User Holding:
Quantity: {quantity}
Avg Price: ₹{avg_price}
Current Value: ₹{current_value}
Unrealized P&L: {unrealized_pnl}%

Return JSON:
{{
    "impact_level": "high/medium/low/none",
    "impact_description": "Detailed explanation",
    "alert_urgency": "immediate/high/normal/low",
    "recommended_action": "hold/review/consider_exit/monitor",
    "estimated_impact_value": 0,
    "reasoning": "Why this assessment"
}}""")
])


def risk_agent(state: GraphState) -> Dict[str, Any]:
    """
    Analyzes how announcements impact user portfolios.
    
    Checks each announcement against user holdings and assesses risk.
    """
    logger.info("Risk Agent: Analyzing portfolio impact")
    
    classified_events = state.get("classified_events", [])
    extracted_metrics = state.get("extracted_metrics", {})
    
    if not classified_events:
        return {"next_step": "market_reaction"}
    
    # Get all user portfolios (in production, this would be from database)
    portfolios = get_user_portfolios()
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = RISK_ANALYSIS_PROMPT | llm
    
    portfolio_impacts = []
    
    for event in classified_events:
        symbol = event.get("symbol")
        
        # Check which users hold this stock
        for user_id, holdings in portfolios.items():
            holding = check_holding(holdings, symbol)
            
            if not holding:
                continue  # User doesn't hold this stock
            
            try:
                # Get metrics for this symbol if available
                metrics_str = json.dumps(extracted_metrics.get(symbol, {}), indent=2)
                
                response = chain.invoke({
                    "symbol": symbol,
                    "event_type": event.get("event_type"),
                    "importance": event.get("importance"),
                    "key_points": json.dumps(event.get("key_points", [])),
                    "metrics": metrics_str,
                    "quantity": holding["quantity"],
                    "avg_price": holding["average_price"],
                    "current_value": holding.get("current_value", 0),
                    "unrealized_pnl": holding.get("unrealized_pnl_pct", 0)
                })
                
                impact = json.loads(response.content)
                
                portfolio_impact = {
                    "user_id": user_id,
                    "announcement_id": event.get("id"),
                    "symbol": symbol,
                    "holding": holding,
                    **impact
                }
                
                portfolio_impacts.append(portfolio_impact)
                
                logger.info(f"Risk analysis for {user_id}/{symbol}: {impact['impact_level']} impact, "
                           f"urgency: {impact['alert_urgency']}")
                
            except Exception as e:
                logger.error(f"Risk analysis error for {user_id}/{symbol}: {e}")
    
    message = AIMessage(
        content=f"Analyzed {len(portfolio_impacts)} portfolio impacts across {len(portfolios)} users"
    )
    
    return {
        "portfolio_impact": portfolio_impacts,
        "messages": state["messages"] + [message],
        "next_step": "market_reaction"
    }
