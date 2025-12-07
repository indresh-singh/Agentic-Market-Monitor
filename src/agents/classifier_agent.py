"""Classifier Agent - Classifies announcements by type and importance."""

from typing import Dict, Any, List
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.models.state import GraphState
from src.models.announcement import EventType, ImportanceLevel
from src.utils.logger import setup_logger
import json

logger = setup_logger(__name__)


CLASSIFICATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert financial analyst specializing in corporate announcements.
    
Your task is to classify announcements into event types and assess their importance.

Event Types:
- quarterly_results: Quarterly financial results
- annual_results: Annual financial results  
- board_meeting: Board meeting notices
- dividend: Dividend declarations
- bonus: Bonus share announcements
- split: Stock split announcements
- buyback: Share buyback programs
- merger_acquisition: M&A announcements
- rating_change: Credit rating changes
- general_announcement: Other announcements

Importance Levels:
- critical: Major market-moving events (earnings beats/misses, M&A, rating downgrades)
- high: Significant events (dividends, board decisions, guidance changes)
- medium: Notable but routine (meeting notices, minor announcements)
- low: Informational only
- negligible: Administrative/procedural

Respond with JSON only."""),
    ("human", """Classify this announcement:

Symbol: {symbol}
Company: {company_name}
Title: {title}
Description: {description}

Return JSON:
{{
    "event_type": "...",
    "importance": "...",
    "reasoning": "Brief explanation",
    "key_points": ["point1", "point2"]
}}""")
])


def classifier_agent(state: GraphState) -> Dict[str, Any]:
    """
    Classifies announcements by type and importance.
    
    Decides which downstream agents should process each announcement.
    """
    logger.info("Classifier Agent: Classifying announcements")
    
    announcements = state.get("announcements", [])
    if not announcements:
        logger.info("No announcements to classify")
        return {"next_step": "end"}
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = CLASSIFICATION_PROMPT | llm
    
    classified_events = []
    
    for announcement in announcements:
        try:
            response = chain.invoke({
                "symbol": announcement.get("symbol", ""),
                "company_name": announcement.get("company_name", ""),
                "title": announcement.get("title", ""),
                "description": announcement.get("description", "")
            })
            
            # Parse JSON response
            classification = json.loads(response.content)
            
            classified_event = {
                **announcement,
                "event_type": classification["event_type"],
                "importance": classification["importance"],
                "classification_reasoning": classification.get("reasoning", ""),
                "key_points": classification.get("key_points", [])
            }
            
            classified_events.append(classified_event)
            logger.info(f"Classified {announcement.get('symbol')}: {classification['event_type']} - {classification['importance']}")
            
        except Exception as e:
            logger.error(f"Classification error for {announcement.get('symbol')}: {e}")
            # Add with unknown classification
            classified_events.append({
                **announcement,
                "event_type": "unknown",
                "importance": "medium"
            })
    
    message = AIMessage(
        content=f"Classified {len(classified_events)} announcements. "
                f"Critical: {sum(1 for e in classified_events if e.get('importance') == 'critical')}, "
                f"High: {sum(1 for e in classified_events if e.get('importance') == 'high')}"
    )
    
    # Determine next steps based on classifications
    has_earnings = any(e.get("event_type") in ["quarterly_results", "annual_results"] 
                       for e in classified_events)
    
    return {
        "classified_events": classified_events,
        "messages": state["messages"] + [message],
        "next_step": "earnings" if has_earnings else "risk"
    }
