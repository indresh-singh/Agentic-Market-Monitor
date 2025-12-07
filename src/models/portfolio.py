"""Portfolio and user data models."""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class PortfolioHolding(BaseModel):
    """User's portfolio holding."""
    
    user_id: str
    symbol: str
    quantity: int
    average_price: float
    current_value: Optional[float] = None
    unrealized_pnl: Optional[float] = None


class PortfolioImpact(BaseModel):
    """Analysis of how an announcement impacts user's portfolio."""
    
    user_id: str
    announcement_id: str
    symbol: str
    holding: Optional[PortfolioHolding] = None
    impact_level: str = Field(description="high/medium/low/none")
    impact_description: str
    recommended_action: Optional[str] = Field(None, description="hold/review/consider_exit/etc")
    estimated_impact_value: Optional[float] = Field(None, description="Estimated ₹ impact")
    alert_urgency: str = Field(description="immediate/high/normal/low")
    analyzed_at: datetime = Field(default_factory=datetime.now)
