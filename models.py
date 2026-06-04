from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EventMetadata(BaseModel):
    queue_depth: Optional[int] = Field(default=None)
    sku_zone: Optional[str] = Field(default=None)
    session_seq: int = Field(...)

class StoreEvent(BaseModel):
    event_id: str = Field(...)
    store_id: str = Field(...)
    camera_id: str = Field(...)
    visitor_id: str = Field(...)
    event_type: str = Field(...)
    timestamp: datetime = Field(...)
    zone_id: Optional[str] = Field(default=None)
    dwell_ms: int = Field(default=0)
    is_staff: bool = Field(default=False)
    confidence: float = Field(...)
    metadata: EventMetadata