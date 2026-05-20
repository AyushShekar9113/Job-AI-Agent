"""User routes for profile and preferences management"""

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from app.database import get_database
from app.models.user import User, UserPreferences
from app.utils.auth import get_current_user_email

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/preferences", response_model=UserPreferences)
async def get_preferences(
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get user job search preferences"""
    user = await db.users.find_one({"email": current_user_email})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPreferences(**user.get("preferences", {}))


@router.put("/preferences", response_model=UserPreferences)
async def update_preferences(
    preferences: UserPreferences,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update user job search preferences"""
    result = await db.users.update_one(
        {"email": current_user_email},
        {
            "$set": {
                "preferences": preferences.dict(),
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return preferences


@router.get("/profile", response_model=User)
async def get_profile(
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get user profile"""
    user = await db.users.find_one({"email": current_user_email})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return User(
        id=str(user["_id"]),
        email=user["email"],
        full_name=user["full_name"],
        created_at=user["created_at"],
        updated_at=user["updated_at"],
        preferences=UserPreferences(**user.get("preferences", {}))
    )
