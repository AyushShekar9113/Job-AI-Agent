"""Scheduler service for background tasks"""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from app.config import settings
from app.database import Database
from app.agents.job_discovery_agent import job_discovery_agent
from app.agents.tracker_agent import tracker_agent
from app.models.user import UserPreferences
from app.utils.logger import get_logger

logger = get_logger(__name__)

scheduler = AsyncIOScheduler()


async def scheduled_job_discovery():
    """Scheduled task to discover new jobs for all users"""
    try:
        logger.info("Starting scheduled job discovery")
        
        db = Database.get_db()
        
        # Get all users with preferences
        users = await db.users.find({}).to_list(1000)
        
        for user in users:
            try:
                preferences = UserPreferences(**user.get("preferences", {}))
                
                # Skip users without target roles
                if not preferences.target_roles:
                    continue
                
                # Example sources (in production, this would be configurable per user)
                sources = [
                    {"type": "greenhouse", "token": "example"},
                    {"type": "lever", "company": "example"}
                ]
                
                # Discover jobs
                new_jobs = await job_discovery_agent.execute(
                    db=db,
                    preferences=preferences,
                    sources=sources
                )
                
                logger.info(f"Discovered {new_jobs} new jobs for user {user['email']}")
            
            except Exception as e:
                logger.error(f"Failed to discover jobs for user {user['email']}: {e}")
        
        logger.info("Scheduled job discovery completed")
    
    except Exception as e:
        logger.error(f"Scheduled job discovery failed: {e}")


async def scheduled_analytics_generation():
    """Scheduled task to generate weekly analytics for all users"""
    try:
        logger.info("Starting scheduled analytics generation")
        
        db = Database.get_db()
        
        # Get all users
        users = await db.users.find({}).to_list(1000)
        
        for user in users:
            try:
                user_id = str(user["_id"])
                
                # Generate analytics
                await tracker_agent.execute(db=db, user_id=user_id)
                
                logger.info(f"Generated analytics for user {user['email']}")
            
            except Exception as e:
                logger.error(f"Failed to generate analytics for user {user['email']}: {e}")
        
        logger.info("Scheduled analytics generation completed")
    
    except Exception as e:
        logger.error(f"Scheduled analytics generation failed: {e}")


def start_scheduler():
    """Start the scheduler with configured jobs"""
    # Job discovery every N hours
    scheduler.add_job(
        scheduled_job_discovery,
        trigger=IntervalTrigger(hours=settings.job_discovery_interval_hours),
        id="job_discovery",
        name="Discover new jobs",
        replace_existing=True
    )
    
    # Weekly analytics generation
    scheduler.add_job(
        scheduled_analytics_generation,
        trigger=CronTrigger(
            day_of_week=settings.analytics_generation_day,
            hour=settings.analytics_generation_hour
        ),
        id="analytics_generation",
        name="Generate weekly analytics",
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Scheduler started")


def stop_scheduler():
    """Stop the scheduler"""
    scheduler.shutdown()
    logger.info("Scheduler stopped")
