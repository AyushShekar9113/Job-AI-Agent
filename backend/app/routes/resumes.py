"""Resume routes for upload and management"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from datetime import datetime
from pathlib import Path
import shutil
from app.database import get_database
from app.models.resume import Resume, ParsedResumeData
from app.utils.auth import get_current_user_email
from app.agents.resume_parser_agent import resume_parser_agent
from app.config import settings

router = APIRouter(prefix="/resumes", tags=["Resumes"])

# Ensure upload directory exists
UPLOAD_DIR = Path(settings.upload_dir)
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload", response_model=Resume, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Upload and parse a resume"""
    # Validate file type
    if not file.filename.endswith(('.pdf', '.docx', '.doc')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are supported"
        )
    
    # Get user
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Save file
    file_path = UPLOAD_DIR / f"{user_id}_{datetime.utcnow().timestamp()}_{file.filename}"
    
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Parse resume using agent
    try:
        parse_result = await resume_parser_agent.execute(str(file_path))
        
        # Create resume document
        resume_doc = {
            "user_id": user_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "uploaded_at": datetime.utcnow(),
            "parsed_data": parse_result["parsed_data"],
            "embedding": parse_result["embedding"]
        }
        
        # Insert resume
        result = await db.resumes.insert_one(resume_doc)
        resume_doc["_id"] = str(result.inserted_id)
        
        return Resume(
            id=resume_doc["_id"],
            user_id=resume_doc["user_id"],
            filename=resume_doc["filename"],
            file_path=resume_doc["file_path"],
            uploaded_at=resume_doc["uploaded_at"],
            parsed_data=ParsedResumeData(**resume_doc["parsed_data"])
        )
    
    except Exception as e:
        # Clean up file if parsing fails
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse resume: {str(e)}"
        )


@router.get("", response_model=List[Resume])
async def get_resumes(
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get all resumes for current user"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    resumes = await db.resumes.find({"user_id": user_id}).to_list(100)
    
    return [
        Resume(
            id=str(resume["_id"]),
            user_id=resume["user_id"],
            filename=resume["filename"],
            file_path=resume["file_path"],
            uploaded_at=resume["uploaded_at"],
            parsed_data=ParsedResumeData(**resume.get("parsed_data", {}))
        )
        for resume in resumes
    ]


@router.get("/{resume_id}", response_model=Resume)
async def get_resume(
    resume_id: str,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get specific resume"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    from bson import ObjectId
    resume = await db.resumes.find_one({
        "_id": ObjectId(resume_id),
        "user_id": str(user["_id"])
    })
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    return Resume(
        id=str(resume["_id"]),
        user_id=resume["user_id"],
        filename=resume["filename"],
        file_path=resume["file_path"],
        uploaded_at=resume["uploaded_at"],
        parsed_data=ParsedResumeData(**resume.get("parsed_data", {}))
    )


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resume(
    resume_id: str,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Delete a resume"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    from bson import ObjectId
    resume = await db.resumes.find_one({
        "_id": ObjectId(resume_id),
        "user_id": str(user["_id"])
    })
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Delete file
    file_path = Path(resume["file_path"])
    file_path.unlink(missing_ok=True)
    
    # Delete from database
    await db.resumes.delete_one({"_id": ObjectId(resume_id)})
    
    return None
