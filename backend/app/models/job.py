"""Job models and schemas"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class JobBase(BaseModel):
    """Base job model"""
    title: str
    company: str
    location: str
    remote: bool = False
    url: str
    description: str
    requirements: List[str] = Field(default_factory=list)
    salary_range: Optional[str] = None
    experience_level: Optional[str] = None


class JobCreate(JobBase):
    """Job creation model"""
    source: str
    posted_date: Optional[datetime] = None


class JobInDB(JobBase):
    """Job model as stored in database"""
    id: str = Field(alias="_id")
    posted_date: Optional[datetime] = None
    discovered_at: datetime
    source: str
    embedding: Optional[List[float]] = None
    status: str = "active"
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class Job(JobBase):
    """Job response model"""
    id: str
    posted_date: Optional[datetime] = None
    discovered_at: datetime
    source: str
    status: str = "active"
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class JobWithScore(Job):
    """Job with match score"""
    match_score: float
    match_explanation: str
