"""Job Discovery Agent for finding and scraping job postings"""

from typing import List, Dict, Any
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.agents.base_agent import BaseAgent
from app.services.scraper_service import scraper_service
from app.services.vector_service import vector_service
from app.models.user import UserPreferences


class JobDiscoveryAgent(BaseAgent):
    """Agent for discovering new job postings"""
    
    def __init__(self):
        """Initialize Job Discovery Agent"""
        super().__init__("JobDiscovery")
    
    async def execute(
        self,
        db: AsyncIOMotorDatabase,
        preferences: UserPreferences,
        sources: List[Dict[str, str]]
    ) -> int:
        """
        Discover and store new job postings
        
        Args:
            db: Database instance
            preferences: User job preferences
            sources: List of job sources to scrape
        
        Returns:
            Number of new jobs discovered
        """
        try:
            self.log_activity("Starting job discovery", {
                "sources_count": len(sources),
                "target_roles": preferences.target_roles
            })
            
            # Scrape jobs from all sources
            all_jobs = await scraper_service.scrape_multiple_sources(sources)
            
            # Filter jobs based on preferences
            filtered_jobs = self._filter_jobs(all_jobs, preferences)
            
            # Generate embeddings for jobs
            jobs_with_embeddings = await self._add_embeddings(filtered_jobs)
            
            # Store new jobs in database
            new_jobs_count = await self._store_jobs(db, jobs_with_embeddings)
            
            self.log_activity("Job discovery completed", {
                "total_scraped": len(all_jobs),
                "filtered": len(filtered_jobs),
                "new_jobs": new_jobs_count
            })
            
            return new_jobs_count
        
        except Exception as e:
            self.log_error("Failed to discover jobs", e)
            raise
    
    def _filter_jobs(
        self,
        jobs: List[Dict[str, Any]],
        preferences: UserPreferences
    ) -> List[Dict[str, Any]]:
        """
        Filter jobs based on user preferences
        
        Args:
            jobs: List of job dictionaries
            preferences: User preferences
        
        Returns:
            Filtered list of jobs
        """
        filtered = []
        
        for job in jobs:
            # Check remote preference
            if preferences.remote_only and not job.get("remote", False):
                continue
            
            # Check location
            if preferences.locations:
                job_location = job.get("location", "").lower()
                if not any(loc.lower() in job_location for loc in preferences.locations):
                    continue
            
            # Check role match
            if preferences.target_roles:
                job_title = job.get("title", "").lower()
                if not any(role.lower() in job_title for role in preferences.target_roles):
                    continue
            
            filtered.append(job)
        
        return filtered
    
    async def _add_embeddings(
        self,
        jobs: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Add embeddings to job postings
        
        Args:
            jobs: List of job dictionaries
        
        Returns:
            Jobs with embeddings added
        """
        for job in jobs:
            # Create job summary for embedding
            job_summary = f"{job['title']} at {job['company']}. {job['description'][:500]}"
            
            # Generate embedding
            embedding = vector_service.generate_embedding(job_summary)
            job["embedding"] = embedding
        
        return jobs
    
    async def _store_jobs(
        self,
        db: AsyncIOMotorDatabase,
        jobs: List[Dict[str, Any]]
    ) -> int:
        """
        Store jobs in database (skip duplicates)
        
        Args:
            db: Database instance
            jobs: List of job dictionaries
        
        Returns:
            Number of new jobs stored
        """
        new_jobs_count = 0
        
        for job in jobs:
            # Check if job already exists (by URL)
            existing = await db.jobs.find_one({"url": job["url"]})
            
            if not existing:
                # Add metadata
                job["discovered_at"] = datetime.utcnow()
                job["status"] = "active"
                
                # Insert job
                await db.jobs.insert_one(job)
                new_jobs_count += 1
        
        return new_jobs_count


# Global agent instance
job_discovery_agent = JobDiscoveryAgent()
