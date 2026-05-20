"""Application models and schemas"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from enum import Enum


class ApplicationStatus(str, Enum):
    """Application status enum"""
    SAVED = "saved"
    APPLIED = "applied"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    OFFER = "offer"


class TimelineEntry(BaseModel):
    """Application timeline entry"""
    status: ApplicationStatus
    date: datetime
    note: Optional[str] = None


class ApplicationBase(BaseModel):
    """Base application model"""
    job_id: str
    resume_id: str


class ApplicationCreate(ApplicationBase):
    """Application creation model"""
    user_id: str
    status: ApplicationStatus = ApplicationStatus.SAVED


class ApplicationUpdate(BaseModel):
    """Application update model"""
    status: Optional[ApplicationStatus] = None
    notes: Optional[str] = None
    cover_letter: Optional[str] = None


class ApplicationInDB(ApplicationBase):
    """Application model as stored in database"""
    id: str = Field(alias="_id")
    user_id: str
    status: ApplicationStatus
    match_score: Optional[float] = None
    match_explanation: Optional[str] = None
    cover_letter: Optional[str] = None
    applied_at: Optional[datetime] = None
    updated_at: datetime
    notes: Optional[str] = None
    timeline: List[TimelineEntry] = Field(default_factory=list)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
        use_enum_values = True


class Application(ApplicationBase):
    """Application response model"""
    id: str
    user_id: str
    status: ApplicationStatus
    match_score: Optional[float] = None
    match_explanation: Optional[str] = None
    cover_letter: Optional[str] = None
    applied_at: Optional[datetime] = None
    updated_at: datetime
    notes: Optional[str] = None
    timeline: List[TimelineEntry] = Field(default_factory=list)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
        use_enum_values = True


class ApplicationStats(BaseModel):
    """Application statistics"""
    total: int
    saved: int
    applied: int
    interview: int
    rejected: int
    offer: int
