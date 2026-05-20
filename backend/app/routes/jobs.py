"""Job routes for job discovery and search"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from bson import ObjectId
from app.database import get_database
from app.models.job import Job, JobWithScore
from app.models.user import UserPreferences
from app.utils.auth import get_current_user_email
from app.agents.job_discovery_agent import job_discovery_agent
from app.agents.matching_agent import matching_agent

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("", response_model=List[JobWithScore])
async def get_ranked_jobs(
    limit: int = 20,
    role: Optional[str] = Query(None),
    experience_level: Optional[str] = Query(None),
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get jobs ranked by match score"""
    print(f"DEBUG: get_ranked_jobs called for {current_user_email} with role={role}, exp={experience_level}")
    # Get user
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Build query
    filter_conditions = [{"status": "active"}]
    
    if role:
        filter_conditions.append({
            "$or": [
                {"title": {"$regex": role, "$options": "i"}},
                {"description": {"$regex": role, "$options": "i"}}
            ]
        })
        
    if experience_level and experience_level != "All Levels":
        filter_conditions.append({
            "$or": [
                {"experience_level": experience_level},
                {"description": {"$regex": experience_level, "$options": "i"}}
            ]
        })
    
    query = {"$and": filter_conditions} if len(filter_conditions) > 1 else filter_conditions[0]
    
    # Get active jobs
    jobs = await db.jobs.find(
        query
    ).sort("discovered_at", -1).limit(limit).to_list(limit)
    
    if not jobs:
        return []
    
    # Get user's latest resume
    resume = await db.resumes.find_one(
        {"user_id": user_id},
        sort=[("uploaded_at", -1)]
    )
    
    if not resume:
        # Return unranked jobs if no resume
        ranked_jobs = [
            {
                **job, 
                "_id": str(job["_id"]),
                "match_score": 0.0,
                "match_explanation": "Resume not uploaded - jobs are unranked"
            }
            for job in jobs
        ]
    else:
        # Rank jobs using matching agent
        ranked_jobs = await matching_agent.rank_jobs(
            resume_data=resume.get("parsed_data", {}),
            resume_embedding=resume.get("embedding", []),
            jobs=[{**job, "_id": str(job["_id"])} for job in jobs]
        )
    
    # Convert to response model
    return [
        JobWithScore(
            id=job["_id"],
            title=job["title"],
            company=job["company"],
            location=job["location"],
            remote=job["remote"],
            url=job["url"],
            description=job["description"],
            requirements=job.get("requirements", []),
            salary_range=job.get("salary_range"),
            experience_level=job.get("experience_level"),
            posted_date=job.get("posted_date"),
            discovered_at=job["discovered_at"],
            source=job["source"],
            status=job["status"],
            match_score=job["match_score"],
            match_explanation=job["match_explanation"]
        )
        for job in ranked_jobs
    ]


@router.get("/{job_id}", response_model=Job)
async def get_job(
    job_id: str,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get specific job details"""
    job = await db.jobs.find_one({"_id": ObjectId(job_id)})
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return Job(
        id=str(job["_id"]),
        title=job["title"],
        company=job["company"],
        location=job["location"],
        remote=job["remote"],
        url=job["url"],
        description=job["description"],
        requirements=job.get("requirements", []),
        salary_range=job.get("salary_range"),
        experience_level=job.get("experience_level"),
        posted_date=job.get("posted_date"),
        discovered_at=job["discovered_at"],
        source=job["source"],
        status=job["status"]
    )


@router.post("/refresh")
async def refresh_jobs(
    background_tasks: BackgroundTasks,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Trigger job discovery (runs in background)"""
    # Get user preferences
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    preferences = UserPreferences(**user.get("preferences", {}))
    
    # Example job sources (in production, this would be configurable)
    sources = [
        {"type": "greenhouse", "token": "example"},
        {"type": "lever", "company": "example"}
    ]
    
    # Run job discovery in background
    background_tasks.add_task(
        job_discovery_agent.execute,
        db=db,
        preferences=preferences,
        sources=sources
    )
    
    return {"message": "Job discovery started in background"}
