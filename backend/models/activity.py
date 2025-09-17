from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from enum import Enum

class ActivityType(str, Enum):
    PHONE_CALL = "phone_call"
    EMAIL = "email"
    MEETING = "meeting"
    PRODUCT_DEMO = "product_demo"
    FOLLOW_UP = "follow_up"
    OTHER = "other"

class ActivityBase(BaseModel):
    customer_id: int
    activity_type: ActivityType
    description: str
    activity_date: Optional[datetime] = None
    files_attached: Optional[List[str]] = None
    next_follow_up: Optional[date] = None

class ActivityCreate(ActivityBase):
    pass

class ActivityUpdate(BaseModel):
    activity_type: Optional[ActivityType] = None
    description: Optional[str] = None
    activity_date: Optional[datetime] = None
    files_attached: Optional[List[str]] = None
    next_follow_up: Optional[date] = None

class Activity(ActivityBase):
    id: int
    created_by: int
    created_at: datetime
    created_by_name: Optional[str] = None
    customer_company_name: Optional[str] = None

    class Config:
        from_attributes = True