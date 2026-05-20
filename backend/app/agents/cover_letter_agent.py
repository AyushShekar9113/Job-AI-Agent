"""Cover Letter Generator Agent for creating personalized cover letters"""

from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.services.groq_service import groq_service
from app.utils.prompts import COVER_LETTER_PROMPT


class CoverLetterAgent(BaseAgent):
    """Agent for generating personalized cover letters"""
    
    def __init__(self):
        """Initialize Cover Letter Agent"""
        super().__init__("CoverLetter")
    
    async def execute(
        self,
        candidate_name: str,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> str:
        """
        Generate a personalized cover letter
        
        Args:
            candidate_name: Candidate's full name
            resume_data: Parsed resume data
            job_data: Job posting data
        
        Returns:
            Generated cover letter text
        """
        try:
            self.log_activity("Generating cover letter", {
                "job_title": job_data.get("title"),
                "company": job_data.get("company")
            })
            
            # Format resume data
            skills = ", ".join(resume_data.get("skills", [])[:10])  # Top 10 skills
            
            experience = "; ".join([
                f"{exp.get('title')} at {exp.get('company')}"
                for exp in resume_data.get("experience", [])[:3]  # Top 3 experiences
            ])
            
            education = ", ".join([
                edu.get("degree", "")
                for edu in resume_data.get("education", [])
            ])
            
            # Create prompt
            prompt = COVER_LETTER_PROMPT.format(
                candidate_name=candidate_name,
                skills=skills,
                experience=experience,
                education=education,
                job_title=job_data.get("title", ""),
                company=job_data.get("company", ""),
                job_description=job_data.get("description", "")[:1000]
            )
            
            # Generate cover letter using Groq
            cover_letter = await groq_service.generate_text(
                prompt=prompt,
                system_prompt="You are a professional cover letter writer. Write compelling, personalized cover letters."
            )
            
            self.log_activity("Cover letter generated successfully")
            
            return cover_letter.strip()
        
        except Exception as e:
            self.log_error("Failed to generate cover letter", e)
            raise


# Global agent instance
cover_letter_agent = CoverLetterAgent()
