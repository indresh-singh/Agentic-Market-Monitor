"""Earnings Agent - Extracts and analyzes financial metrics from earnings announcements."""

from typing import Dict, Any
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.models.state import GraphState
from src.utils.logger import setup_logger
import json

logger = setup_logger(__name__)


EARNINGS_EXTRACTION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a financial data extraction expert. Extract key metrics from earnings announcements.

Extract the following if available:
- Revenue (in crores/millions)
- Revenue YoY % change
- Net Profit (in crores/millions)
- Profit YoY % change
- EPS (Earnings Per Share)
- Profit Margin %
- Quarter (Q1/Q2/Q3/Q4)
- Fiscal Year

Also determine:
- Did the company beat, miss, or meet estimates (if mentioned)?
- Any guidance changes or management commentary

Return JSON only."""),
    ("human", """Extract earnings metrics from this announcement:

Symbol: {symbol}
Company: {company_name}
Title: {title}
Description: {description}

Return JSON:
{{
    "quarter": "Q4",
    "fiscal_year": "FY2024",
    "revenue": 50000,
    "revenue_yoy_change": 7.2,
    "net_profit": 12000,
    "profit_yoy_change": -4.0,
    "eps": 45.50,
    "margin": 24.0,
    "revenue_vs_estimate": "beat/miss/inline",
    "profit_vs_estimate": "beat/miss/inline",
    "key_highlights": ["highlight1", "highlight2"]
}}

Use null for unavailable data.""")
])


def earnings_agent(state: GraphState) -> Dict[str, Any]:
    """
    Extracts financial metrics from earnings announcements.
    
    Only processes events classified as quarterly_results or annual_results.
    """
    logger.info("Earnings Agent: Extracting financial metrics")
    
    classified_events = state.get("classified_events", [])
    earnings_events = [
        e for e in classified_events 
        if e.get("event_type") in ["quarterly_results", "annual_results"]
    ]
    
    if not earnings_events:
        logger.info("No earnings announcements to process")
        return {"next_step": "risk"}
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = EARNINGS_EXTRACTION_PROMPT | llm
    
    extracted_metrics = {}
    
    for event in earnings_events:
        try:
            response = chain.invoke({
                "symbol": event.get("symbol", ""),
                "company_name": event.get("company_name", ""),
                "title": event.get("title", ""),
                "description": event.get("description", "")
            })
            
            metrics = json.loads(response.content)
            symbol = event.get("symbol")
            extracted_metrics[symbol] = metrics
            
            logger.info(f"Extracted metrics for {symbol}: Revenue {metrics.get('revenue_yoy_change')}% YoY, "
                       f"Profit {metrics.get('profit_yoy_change')}% YoY")
            
        except Exception as e:
            logger.error(f"Earnings extraction error for {event.get('symbol')}: {e}")
    
    message = AIMessage(
        content=f"Extracted earnings metrics for {len(extracted_metrics)} companies"
    )
    
    return {
        "extracted_metrics": extracted_metrics,
        "messages": state["messages"] + [message],
        "next_step": "risk"
    }
