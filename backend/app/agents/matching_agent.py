"""Matching Agent for calculating job-resume compatibility"""

from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.services.groq_service import groq_service
from app.services.vector_service import vector_service
from app.utils.prompts import JOB_MATCHING_PROMPT


class MatchingAgent(BaseAgent):
    """Agent for matching jobs with resumes"""
    
    def __init__(self):
        """Initialize Matching Agent"""
        super().__init__("Matching")
    
    async def execute(
        self,
        resume_data: Dict[str, Any],
        resume_embedding: List[float],
        job_data: Dict[str, Any],
        job_embedding: List[float]
    ) -> Dict[str, Any]:
        """
        Calculate match score between resume and job
        
        Args:
            resume_data: Parsed resume data
            resume_embedding: Resume embedding vector
            job_data: Job posting data
            job_embedding: Job embedding vector
        
        Returns:
            Dictionary with match_score and match_explanation
        """
        try:
            self.log_activity("Calculating job match", {
                "job_title": job_data.get("title"),
                "company": job_data.get("company")
            })
            
            # Calculate semantic similarity
            semantic_score = vector_service.calculate_similarity(
                resume_embedding,
                job_embedding
            )
            
            # Use LLM for detailed matching analysis
            llm_analysis = await self._get_llm_analysis(resume_data, job_data)
            
            # Combine scores (70% LLM, 30% semantic)
            final_score = (llm_analysis["match_score"] * 0.7) + (semantic_score * 100 * 0.3)
            
            result = {
                "match_score": round(final_score, 2),
                "match_explanation": llm_analysis["explanation"],
                "matching_points": llm_analysis.get("matching_points", []),
                "gaps": llm_analysis.get("gaps", [])
            }
            
            self.log_activity("Match calculation completed", {
                "score": result["match_score"]
            })
            
            return result
        
        except Exception as e:
            self.log_error("Failed to calculate match", e)
            raise
    
    async def _get_llm_analysis(
        self,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Get detailed matching analysis from LLM
        
        Args:
            resume_data: Parsed resume data
            job_data: Job posting data
        
        Returns:
            LLM analysis with score and explanation
        """
        # Format resume data
        skills = ", ".join(resume_data.get("skills", []))
        experience = "; ".join([
            f"{exp.get('title')} at {exp.get('company')}"
            for exp in resume_data.get("experience", [])
        ])
        education = ", ".join([
            edu.get("degree", "")
            for edu in resume_data.get("education", [])
        ])
        
        # Format job data
        requirements = ", ".join(job_data.get("requirements", []))
        
        # Create prompt
        prompt = JOB_MATCHING_PROMPT.format(
            skills=skills,
            experience=experience,
            education=education,
            job_title=job_data.get("title", ""),
            company=job_data.get("company", ""),
            job_description=job_data.get("description", "")[:1000],
            requirements=requirements or "See job description"
        )
        
        # Get structured response from LLM
        analysis = await groq_service.generate_structured(
            prompt=prompt,
            system_prompt="You are an expert career advisor. Provide accurate job matching analysis in JSON format."
        )
        
        return analysis
    
    async def rank_jobs(
        self,
        resume_data: Dict[str, Any],
        resume_embedding: List[float],
        jobs: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Rank multiple jobs by match score
        
        Args:
            resume_data: Parsed resume data
            resume_embedding: Resume embedding vector
            jobs: List of job postings
        
        Returns:
            Jobs sorted by match score (highest first)
        """
        try:
            self.log_activity("Ranking jobs", {"count": len(jobs)})
            
            ranked_jobs = []
            
            for job in jobs:
                match_result = await self.execute(
                    resume_data=resume_data,
                    resume_embedding=resume_embedding,
                    job_data=job,
                    job_embedding=job.get("embedding", [])
                )
                
                job_with_score = {**job, **match_result}
                ranked_jobs.append(job_with_score)
            
            # Sort by match score (descending)
            ranked_jobs.sort(key=lambda x: x["match_score"], reverse=True)
            
            self.log_activity("Job ranking completed")
            
            return ranked_jobs
        
        except Exception as e:
            self.log_error("Failed to rank jobs", e)
            raise


# Global agent instance
matching_agent = MatchingAgent()
