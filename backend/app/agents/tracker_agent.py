"""Application Tracker Agent for analytics and insights"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.agents.base_agent import BaseAgent
from app.services.groq_service import groq_service
from app.utils.prompts import WEEKLY_INSIGHTS_PROMPT, SKILL_GAP_ANALYSIS_PROMPT
from app.models.analytics import WeeklyMetrics


class TrackerAgent(BaseAgent):
    """Agent for tracking applications and generating insights"""
    
    def __init__(self):
        """Initialize Tracker Agent"""
        super().__init__("Tracker")
    
    async def execute(
        self,
        db: AsyncIOMotorDatabase,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Generate weekly analytics and insights
        
        Args:
            db: Database instance
            user_id: User ID
        
        Returns:
            Weekly analytics data
        """
        try:
            self.log_activity("Generating weekly analytics", {"user_id": user_id})
            
            # Calculate week start (last Sunday)
            today = datetime.utcnow()
            week_start = today - timedelta(days=today.weekday() + 1)
            week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Gather metrics
            metrics = await self._gather_metrics(db, user_id, week_start)
            
            # Generate AI insights
            insights = await self._generate_insights(db, user_id, metrics)
            
            # Store analytics
            analytics_data = {
                "user_id": user_id,
                "week_start": week_start,
                "metrics": metrics.dict(),
                "insights": insights
            }
            
            await db.analytics.insert_one(analytics_data)
            
            self.log_activity("Weekly analytics generated successfully")
            
            return analytics_data
        
        except Exception as e:
            self.log_error("Failed to generate analytics", e)
            raise
    
    async def _gather_metrics(
        self,
        db: AsyncIOMotorDatabase,
        user_id: str,
        week_start: datetime
    ) -> WeeklyMetrics:
        """
        Gather weekly metrics
        
        Args:
            db: Database instance
            user_id: User ID
            week_start: Start of the week
        
        Returns:
            Weekly metrics
        """
        # Count jobs discovered this week
        jobs_discovered = await db.jobs.count_documents({
            "discovered_at": {"$gte": week_start}
        })
        
        # Count applications sent this week
        applications_sent = await db.applications.count_documents({
            "user_id": user_id,
            "status": "applied",
            "applied_at": {"$gte": week_start}
        })
        
        # Count interviews scheduled
        interviews_scheduled = await db.applications.count_documents({
            "user_id": user_id,
            "status": "interview",
            "updated_at": {"$gte": week_start}
        })
        
        # Calculate average match score
        pipeline = [
            {"$match": {"user_id": user_id, "match_score": {"$exists": True}}},
            {"$group": {"_id": None, "avg_score": {"$avg": "$match_score"}}}
        ]
        
        avg_result = await db.applications.aggregate(pipeline).to_list(1)
        avg_match_score = avg_result[0]["avg_score"] if avg_result else 0.0
        
        # Get top skills matched (from recent applications)
        top_skills = await self._get_top_skills(db, user_id)
        
        # Identify skill gaps
        skill_gaps = await self._identify_skill_gaps(db, user_id)
        
        return WeeklyMetrics(
            jobs_discovered=jobs_discovered,
            applications_sent=applications_sent,
            interviews_scheduled=interviews_scheduled,
            avg_match_score=round(avg_match_score, 2),
            top_skills_matched=top_skills,
            skill_gaps=skill_gaps
        )
    
    async def _get_top_skills(
        self,
        db: AsyncIOMotorDatabase,
        user_id: str
    ) -> List[str]:
        """Get top matched skills from recent applications"""
        # Get user's resume
        resume = await db.resumes.find_one({"user_id": user_id})
        
        if resume and resume.get("parsed_data"):
            skills = resume["parsed_data"].get("skills", [])
            return skills[:5]  # Top 5 skills
        
        return []
    
    async def _identify_skill_gaps(
        self,
        db: AsyncIOMotorDatabase,
        user_id: str
    ) -> List[str]:
        """Identify skill gaps based on job requirements"""
        # This is a simplified version
        # In production, you'd analyze job requirements vs resume skills
        return []
    
    async def _generate_insights(
        self,
        db: AsyncIOMotorDatabase,
        user_id: str,
        metrics: WeeklyMetrics
    ) -> str:
        """
        Generate AI-powered weekly insights
        
        Args:
            db: Database instance
            user_id: User ID
            metrics: Weekly metrics
        
        Returns:
            Insights text
        """
        # Get recent application history
        applications = await db.applications.find(
            {"user_id": user_id}
        ).sort("updated_at", -1).limit(10).to_list(10)
        
        app_history = "\n".join([
            f"- {app.get('status', 'unknown')}: Job ID {app.get('job_id')}"
            for app in applications
        ])
        
        # Create prompt
        prompt = WEEKLY_INSIGHTS_PROMPT.format(
            jobs_discovered=metrics.jobs_discovered,
            applications_sent=metrics.applications_sent,
            interviews_scheduled=metrics.interviews_scheduled,
            avg_match_score=metrics.avg_match_score,
            top_skills=", ".join(metrics.top_skills_matched),
            skill_gaps=", ".join(metrics.skill_gaps) if metrics.skill_gaps else "None identified",
            application_history=app_history or "No recent applications"
        )
        
        # Generate insights using Groq
        insights = await groq_service.generate_text(
            prompt=prompt,
            model=None,  # Use default reasoning model
            system_prompt="You are a career coach providing weekly insights to job seekers."
        )
        
        return insights.strip()


# Global agent instance
tracker_agent = TrackerAgent()
