"""Application routes for managing job applications"""

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
from app.database import get_database
from app.models.application import (
    Application, ApplicationCreate, ApplicationUpdate,
    ApplicationStatus, ApplicationStats, TimelineEntry
)
from app.utils.auth import get_current_user_email
from app.agents.cover_letter_agent import cover_letter_agent
from app.agents.matching_agent import matching_agent

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("", response_model=Application, status_code=status.HTTP_201_CREATED)
async def create_application(
    app_data: ApplicationCreate,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Save a job application"""
    # Get user
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Check if application already exists
    existing = await db.applications.find_one({
        "user_id": user_id,
        "job_id": app_data.job_id
    })
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Application already exists for this job"
        )
    
    # Get job and resume for match calculation
    job = await db.jobs.find_one({"_id": ObjectId(app_data.job_id)})
    resume = await db.resumes.find_one({"_id": ObjectId(app_data.resume_id)})
    
    if not job or not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job or resume not found"
        )
    
    # Calculate match score
    match_result = await matching_agent.execute(
        resume_data=resume.get("parsed_data", {}),
        resume_embedding=resume.get("embedding", []),
        job_data={**job, "_id": str(job["_id"])},
        job_embedding=job.get("embedding", [])
    )
    
    # Create application document
    app_doc = {
        "user_id": user_id,
        "job_id": app_data.job_id,
        "resume_id": app_data.resume_id,
        "status": app_data.status.value,
        "match_score": match_result["match_score"],
        "match_explanation": match_result["match_explanation"],
        "cover_letter": None,
        "applied_at": None,
        "updated_at": datetime.utcnow(),
        "notes": None,
        "timeline": [
            {
                "status": app_data.status.value,
                "date": datetime.utcnow(),
                "note": "Application created"
            }
        ]
    }
    
    # Insert application
    result = await db.applications.insert_one(app_doc)
    app_doc["_id"] = str(result.inserted_id)
    
    return Application(**{**app_doc, "id": app_doc["_id"]})


@router.get("", response_model=List[Application])
async def get_applications(
    status_filter: Optional[ApplicationStatus] = None,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get all applications for current user"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Build query
    query = {"user_id": user_id}
    if status_filter:
        query["status"] = status_filter.value
    
    applications = await db.applications.find(query).sort("updated_at", -1).to_list(100)
    
    return [
        Application(**{**app, "id": str(app["_id"])})
        for app in applications
    ]


@router.patch("/{application_id}", response_model=Application)
async def update_application(
    application_id: str,
    update_data: ApplicationUpdate,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update application status or notes"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Get application
    app = await db.applications.find_one({
        "_id": ObjectId(application_id),
        "user_id": user_id
    })
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Build update
    update_fields = {"updated_at": datetime.utcnow()}
    
    if update_data.status:
        update_fields["status"] = update_data.status.value
        
        # Add to timeline
        timeline_entry = {
            "status": update_data.status.value,
            "date": datetime.utcnow(),
            "note": update_data.notes or f"Status changed to {update_data.status.value}"
        }
        
        await db.applications.update_one(
            {"_id": ObjectId(application_id)},
            {"$push": {"timeline": timeline_entry}}
        )
        
        # Set applied_at if status is applied
        if update_data.status == ApplicationStatus.APPLIED:
            update_fields["applied_at"] = datetime.utcnow()
    
    if update_data.notes is not None:
        update_fields["notes"] = update_data.notes
    
    if update_data.cover_letter is not None:
        update_fields["cover_letter"] = update_data.cover_letter
    
    # Update application
    await db.applications.update_one(
        {"_id": ObjectId(application_id)},
        {"$set": update_fields}
    )
    
    # Get updated application
    updated_app = await db.applications.find_one({"_id": ObjectId(application_id)})
    
    return Application(**{**updated_app, "id": str(updated_app["_id"])})


@router.post("/{application_id}/cover-letter")
async def generate_cover_letter(
    application_id: str,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Generate cover letter for application"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Get application
    app = await db.applications.find_one({
        "_id": ObjectId(application_id),
        "user_id": user_id
    })
    
    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Get job and resume
    job = await db.jobs.find_one({"_id": ObjectId(app["job_id"])})
    resume = await db.resumes.find_one({"_id": ObjectId(app["resume_id"])})
    
    if not job or not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job or resume not found"
        )
    
    # Generate cover letter
    cover_letter = await cover_letter_agent.execute(
        candidate_name=user["full_name"],
        resume_data=resume.get("parsed_data", {}),
        job_data={**job, "_id": str(job["_id"])}
    )
    
    # Update application with cover letter
    await db.applications.update_one(
        {"_id": ObjectId(application_id)},
        {"$set": {"cover_letter": cover_letter, "updated_at": datetime.utcnow()}}
    )
    
    return {"cover_letter": cover_letter}


@router.get("/stats", response_model=ApplicationStats)
async def get_application_stats(
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get application statistics"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Count applications by status
    total = await db.applications.count_documents({"user_id": user_id})
    saved = await db.applications.count_documents({"user_id": user_id, "status": "saved"})
    applied = await db.applications.count_documents({"user_id": user_id, "status": "applied"})
    interview = await db.applications.count_documents({"user_id": user_id, "status": "interview"})
    rejected = await db.applications.count_documents({"user_id": user_id, "status": "rejected"})
    offer = await db.applications.count_documents({"user_id": user_id, "status": "offer"})
    
    return ApplicationStats(
        total=total,
        saved=saved,
        applied=applied,
        interview=interview,
        rejected=rejected,
        offer=offer
    )
