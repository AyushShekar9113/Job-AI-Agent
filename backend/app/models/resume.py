"""Resume models and schemas"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class Experience(BaseModel):
    """Work experience entry"""
    title: str
    company: str
    duration: str
    description: str


class Education(BaseModel):
    """Education entry"""
    degree: str
    institution: str
    year: str


class ParsedResumeData(BaseModel):
    """Parsed resume data structure"""
    skills: List[str] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)


class ResumeBase(BaseModel):
    """Base resume model"""
    filename: str
    file_path: str


class ResumeCreate(ResumeBase):
    """Resume creation model"""
    user_id: str


class ResumeInDB(ResumeBase):
    """Resume model as stored in database"""
    id: str = Field(alias="_id")
    user_id: str
    uploaded_at: datetime
    parsed_data: ParsedResumeData = Field(default_factory=ParsedResumeData)
    embedding: Optional[List[float]] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class Resume(ResumeBase):
    """Resume response model"""
    id: str
    user_id: str
    uploaded_at: datetime
    parsed_data: ParsedResumeData
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
