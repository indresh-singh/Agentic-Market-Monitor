"""Communication Agent - Generates and sends personalized notifications."""

from typing import Dict, Any
from datetime import datetime
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.models.state import GraphState
from src.tools.email_sender import send_email
from src.utils.logger import setup_logger
import json

logger = setup_logger(__name__)


NOTIFICATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a professional financial communication specialist. 
    
Create personalized, concise email notifications for users about their portfolio holdings.

Guidelines:
- Be clear and professional
- Highlight key impacts
- Include actionable insights
- Use proper financial terminology
- Keep it concise but informative

Generate both subject line and email body."""),
    ("human", """Create notification for user:

Alert Details:
Symbol: {symbol}
Event Type: {event_type}
Urgency: {urgency}
Impact Level: {impact_level}

Event:
{title}

Impact Analysis:
{impact_description}

Recommended Action: {recommended_action}

Market Reaction:
Price Change: {price_change}%
Sentiment: {market_sentiment}

Return JSON:
{{
    "subject": "Email subject line",
    "body": "Email body in HTML format",
    "summary": "One-line summary for push notification"
}}""")
])


def communication_agent(state: GraphState) -> Dict[str, Any]:
    """
    Generates personalized notifications and sends them through appropriate channels.
    
    Creates customized messages based on:
    - User's specific holdings
    - Event severity
    - Market reactions
    - Urgency level
    """
    logger.info("Communication Agent: Generating and sending notifications")
    
    alerts = state.get("alerts", [])
    
    if not alerts:
        logger.info("No alerts to send")
        return {"next_step": "end"}
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
    chain = NOTIFICATION_PROMPT | llm
    
    notifications = []
    sent_count = 0
    
    for alert in alerts:
        if not alert.get("should_notify"):
            continue
        
        try:
            # Generate personalized message
            response = chain.invoke({
                "symbol": alert["symbol"],
                "event_type": alert["event_type"],
                "urgency": alert["urgency"],
                "impact_level": alert["impact_level"],
                "title": alert["title"],
                "impact_description": alert["impact_description"],
                "recommended_action": alert["recommended_action"],
                "price_change": alert.get("price_change", 0),
                "market_sentiment": alert.get("market_sentiment", "unknown")
            })
            
            notification_content = json.loads(response.content)
            
            notification = {
                "user_id": alert["user_id"],
                "symbol": alert["symbol"],
                "urgency": alert["urgency"],
                "channels": alert["notification_channels"],
                "subject": notification_content["subject"],
                "body": notification_content["body"],
                "summary": notification_content["summary"],
                "created_at": datetime.now().isoformat()
            }
            
            notifications.append(notification)
            
            # Send through appropriate channels
            if "email" in alert["notification_channels"]:
                success = send_email(
                    user_id=alert["user_id"],
                    subject=notification_content["subject"],
                    body=notification_content["body"]
                )
                
                if success:
                    sent_count += 1
                    logger.info(f"Email sent to {alert['user_id']} for {alert['symbol']}")
            
            # TODO: Implement SMS and push notifications
            
        except Exception as e:
            logger.error(f"Communication error for {alert['user_id']}/{alert['symbol']}: {e}")
    
    message = AIMessage(
        content=f"Generated {len(notifications)} notifications, sent {sent_count} emails"
    )
    
    return {
        "notifications": notifications,
        "messages": state["messages"] + [message],
        "next_step": "end"
    }
