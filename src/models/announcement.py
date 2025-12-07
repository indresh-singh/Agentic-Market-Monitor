"""Announcement data models."""

from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class EventType(str, Enum):
    """Types of corporate events."""
    QUARTERLY_RESULTS = "quarterly_results"
    ANNUAL_RESULTS = "annual_results"
    BOARD_MEETING = "board_meeting"
    DIVIDEND = "dividend"
    BONUS = "bonus"
    SPLIT = "split"
    BUYBACK = "buyback"
    MERGER_ACQUISITION = "merger_acquisition"
    RATING_CHANGE = "rating_change"
    GENERAL_ANNOUNCEMENT = "general_announcement"
    UNKNOWN = "unknown"


class ImportanceLevel(str, Enum):
    """Importance levels for announcements."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NEGLIGIBLE = "negligible"


class Announcement(BaseModel):
    """Model for a corporate announcement."""
    
    id: str = Field(description="Unique identifier for the announcement")
    symbol: str = Field(description="Stock symbol (e.g., RELIANCE, INFY)")
    company_name: str = Field(description="Company name")
    title: str = Field(description="Announcement title")
    description: Optional[str] = Field(None, description="Full announcement text")
    event_type: EventType = Field(EventType.UNKNOWN, description="Classified event type")
    importance: ImportanceLevel = Field(ImportanceLevel.MEDIUM, description="Importance level")
    timestamp: datetime = Field(description="When the announcement was published")
    source_url: Optional[str] = Field(None, description="URL to original announcement")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        use_enum_values = True
