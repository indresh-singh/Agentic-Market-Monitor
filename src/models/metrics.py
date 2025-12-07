"""Financial and market metrics models."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class EarningsMetrics(BaseModel):
    """Extracted earnings metrics from announcements."""
    
    symbol: str
    quarter: str = Field(description="Q1, Q2, Q3, Q4")
    fiscal_year: str
    revenue: Optional[float] = None
    revenue_yoy_change: Optional[float] = None
    net_profit: Optional[float] = None
    profit_yoy_change: Optional[float] = None
    eps: Optional[float] = None
    margin: Optional[float] = None
    
    # Comparison to expectations
    revenue_vs_estimate: Optional[str] = Field(None, description="beat/miss/inline")
    profit_vs_estimate: Optional[str] = Field(None, description="beat/miss/inline")
    
    # Extracted from announcement
    extracted_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        use_enum_values = True


class MarketMetrics(BaseModel):
    """Market reaction and price data."""
    
    symbol: str
    timestamp: datetime
    current_price: float
    price_change: float = Field(description="Change from previous close")
    price_change_percent: float
    volume: Optional[int] = None
    volume_change_percent: Optional[float] = None
    
    # Reaction analysis
    reaction_sentiment: Optional[str] = Field(None, description="positive/negative/neutral")
    volatility: Optional[float] = None
