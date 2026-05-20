"""Web scraping service for job discovery"""

import aiohttp
import asyncio
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ScraperService:
    """Service for scraping job postings from various sources"""
    
    def __init__(self):
        """Initialize scraper"""
        self.user_agent = settings.scraper_user_agent
        self.rate_limit = settings.scraper_rate_limit_seconds
    
    async def scrape_greenhouse_jobs(
        self,
        company_board_token: str
    ) -> List[Dict[str, Any]]:
        """
        Scrape jobs from Greenhouse API
        
        Args:
            company_board_token: Greenhouse board token
        
        Returns:
            List of job dictionaries
        """
        try:
            url = f"https://boards-api.greenhouse.io/v1/boards/{company_board_token}/jobs"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        jobs = []
                        
                        for job in data.get("jobs", []):
                            jobs.append({
                                "title": job.get("title", ""),
                                "company": company_board_token,
                                "location": job.get("location", {}).get("name", ""),
                                "remote": "remote" in job.get("location", {}).get("name", "").lower(),
                                "url": job.get("absolute_url", ""),
                                "description": job.get("content", ""),
                                "requirements": [],
                                "source": "greenhouse",
                                "posted_date": None
                            })
                        
                        logger.info(f"Scraped {len(jobs)} jobs from Greenhouse: {company_board_token}")
                        return jobs
                    
                    else:
                        logger.warning(f"Failed to scrape Greenhouse: {response.status}")
                        return []
            
            await asyncio.sleep(self.rate_limit)
        
        except Exception as e:
            logger.error(f"Error scraping Greenhouse: {e}")
            return []
    
    async def scrape_lever_jobs(
        self,
        company_name: str
    ) -> List[Dict[str, Any]]:
        """
        Scrape jobs from Lever API
        
        Args:
            company_name: Lever company name
        
        Returns:
            List of job dictionaries
        """
        try:
            url = f"https://api.lever.co/v0/postings/{company_name}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        jobs = []
                        
                        for job in data:
                            jobs.append({
                                "title": job.get("text", ""),
                                "company": company_name,
                                "location": job.get("categories", {}).get("location", ""),
                                "remote": job.get("workplaceType", "") == "remote",
                                "url": job.get("hostedUrl", ""),
                                "description": job.get("description", ""),
                                "requirements": [],
                                "source": "lever",
                                "posted_date": datetime.fromtimestamp(
                                    job.get("createdAt", 0) / 1000
                                ) if job.get("createdAt") else None
                            })
                        
                        logger.info(f"Scraped {len(jobs)} jobs from Lever: {company_name}")
                        return jobs
                    
                    else:
                        logger.warning(f"Failed to scrape Lever: {response.status}")
                        return []
            
            await asyncio.sleep(self.rate_limit)
        
        except Exception as e:
            logger.error(f"Error scraping Lever: {e}")
            return []
    
    async def scrape_generic_career_page(
        self,
        url: str,
        company_name: str
    ) -> List[Dict[str, Any]]:
        """
        Scrape jobs from a generic career page (basic HTML parsing)
        
        Args:
            url: Career page URL
            company_name: Company name
        
        Returns:
            List of job dictionaries
        """
        try:
            headers = {"User-Agent": self.user_agent}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        soup = BeautifulSoup(html, 'html.parser')
                        
                        # This is a basic implementation
                        # In production, you'd need custom parsers for each site
                        jobs = []
                        
                        # Look for common job listing patterns
                        job_elements = soup.find_all(['div', 'li'], class_=lambda x: x and any(
                            keyword in str(x).lower() 
                            for keyword in ['job', 'position', 'opening', 'career']
                        ))
                        
                        for element in job_elements[:10]:  # Limit to 10
                            title = element.find(['h2', 'h3', 'a'])
                            if title:
                                jobs.append({
                                    "title": title.get_text(strip=True),
                                    "company": company_name,
                                    "location": "Unknown",
                                    "remote": False,
                                    "url": url,
                                    "description": element.get_text(strip=True)[:500],
                                    "requirements": [],
                                    "source": "career_page",
                                    "posted_date": None
                                })
                        
                        logger.info(f"Scraped {len(jobs)} jobs from {company_name} career page")
                        return jobs
                    
                    else:
                        logger.warning(f"Failed to scrape career page: {response.status}")
                        return []
            
            await asyncio.sleep(self.rate_limit)
        
        except Exception as e:
            logger.error(f"Error scraping career page: {e}")
            return []
    
    async def scrape_multiple_sources(
        self,
        sources: List[Dict[str, str]]
    ) -> List[Dict[str, Any]]:
        """
        Scrape jobs from multiple sources concurrently
        
        Args:
            sources: List of source configurations
                [{"type": "greenhouse", "token": "..."}, ...]
        
        Returns:
            Combined list of jobs
        """
        tasks = []
        
        for source in sources:
            if source["type"] == "greenhouse":
                tasks.append(self.scrape_greenhouse_jobs(source["token"]))
            elif source["type"] == "lever":
                tasks.append(self.scrape_lever_jobs(source["company"]))
            elif source["type"] == "career_page":
                tasks.append(self.scrape_generic_career_page(
                    source["url"],
                    source["company"]
                ))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_jobs = []
        for result in results:
            if isinstance(result, list):
                all_jobs.extend(result)
        
        logger.info(f"Total jobs scraped from all sources: {len(all_jobs)}")
        return all_jobs


# Global service instance
scraper_service = ScraperService()
