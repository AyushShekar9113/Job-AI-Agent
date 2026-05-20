"""Analytics models and schemas"""

from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
from bson import ObjectId


class WeeklyMetrics(BaseModel):
    """Weekly analytics metrics"""
    jobs_discovered: int = 0
    applications_sent: int = 0
    interviews_scheduled: int = 0
    avg_match_score: float = 0.0
    top_skills_matched: List[str] = Field(default_factory=list)
    skill_gaps: List[str] = Field(default_factory=list)


class AnalyticsBase(BaseModel):
    """Base analytics model"""
    week_start: datetime
    metrics: WeeklyMetrics


class AnalyticsCreate(AnalyticsBase):
    """Analytics creation model"""
    user_id: str
    insights: str


class AnalyticsInDB(AnalyticsBase):
    """Analytics model as stored in database"""
    id: str = Field(alias="_id")
    user_id: str
    insights: str
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class Analytics(AnalyticsBase):
    """Analytics response model"""
    id: str
    user_id: str
    insights: str
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class SkillGap(BaseModel):
    """Skill gap analysis"""
    skill: str
    frequency: int
    importance: str
