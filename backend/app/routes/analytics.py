"""Analytics routes for insights and trends"""

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List
from app.database import get_database
from app.models.analytics import Analytics
from app.utils.auth import get_current_user_email
from app.agents.tracker_agent import tracker_agent

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/weekly", response_model=List[Analytics])
async def get_weekly_analytics(
    limit: int = 4,
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get weekly analytics (last N weeks)"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Get analytics
    analytics_list = await db.analytics.find(
        {"user_id": user_id}
    ).sort("week_start", -1).limit(limit).to_list(limit)
    
    return [
        Analytics(**{**analytics, "id": str(analytics["_id"])})
        for analytics in analytics_list
    ]


@router.post("/generate")
async def generate_weekly_analytics(
    current_user_email: str = Depends(get_current_user_email),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Generate analytics for current week"""
    user = await db.users.find_one({"email": current_user_email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user_id = str(user["_id"])
    
    # Generate analytics using tracker agent
    analytics_data = await tracker_agent.execute(db=db, user_id=user_id)
    
    return {
        "message": "Analytics generated successfully",
        "insights": analytics_data["insights"]
    }
