"""Resume Parser Agent for extracting structured data from resumes"""

from typing import Dict, Any
import PyPDF2
import docx
from pathlib import Path
from app.agents.base_agent import BaseAgent
from app.services.groq_service import groq_service
from app.services.vector_service import vector_service
from app.utils.prompts import RESUME_PARSING_PROMPT


class ResumeParserAgent(BaseAgent):
    """Agent for parsing and extracting information from resumes"""
    
    def __init__(self):
        """Initialize Resume Parser Agent"""
        super().__init__("ResumeParser")
    
    async def execute(self, file_path: str) -> Dict[str, Any]:
        """
        Parse resume and extract structured information
        
        Args:
            file_path: Path to resume file (PDF or DOCX)
        
        Returns:
            Dictionary containing parsed resume data and embedding
        """
        try:
            self.log_activity("Starting resume parsing", {"file": file_path})
            
            # Extract text from file
            resume_text = self._extract_text(file_path)
            
            if not resume_text:
                raise ValueError("Could not extract text from resume")
            
            # Use Groq LLM to parse resume
            prompt = RESUME_PARSING_PROMPT.format(resume_text=resume_text)
            
            parsed_data = await groq_service.generate_structured(
                prompt=prompt,
                system_prompt="You are an expert resume parser. Always return valid JSON."
            )
            
            # Generate embedding for the resume
            resume_summary = self._create_resume_summary(parsed_data)
            embedding = vector_service.generate_embedding(resume_summary)
            
            result = {
                "parsed_data": parsed_data,
                "embedding": embedding
            }
            
            self.log_activity("Resume parsing completed", {
                "skills_count": len(parsed_data.get("skills", [])),
                "experience_count": len(parsed_data.get("experience", []))
            })
            
            return result
        
        except Exception as e:
            self.log_error("Failed to parse resume", e)
            raise
    
    def _extract_text(self, file_path: str) -> str:
        """
        Extract text from PDF or DOCX file
        
        Args:
            file_path: Path to file
        
        Returns:
            Extracted text
        """
        path = Path(file_path)
        
        if path.suffix.lower() == '.pdf':
            return self._extract_from_pdf(file_path)
        elif path.suffix.lower() in ['.docx', '.doc']:
            return self._extract_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text
        except Exception as e:
            self.log_error("Failed to extract text from PDF", e)
            raise
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            self.log_error("Failed to extract text from DOCX", e)
            raise
    
    def _create_resume_summary(self, parsed_data: Dict[str, Any]) -> str:
        """
        Create a text summary of resume for embedding
        
        Args:
            parsed_data: Parsed resume data
        
        Returns:
            Resume summary text
        """
        skills = ", ".join(parsed_data.get("skills", []))
        experience_titles = [exp.get("title", "") for exp in parsed_data.get("experience", [])]
        education = [edu.get("degree", "") for edu in parsed_data.get("education", [])]
        
        summary = f"Skills: {skills}. "
        summary += f"Experience: {', '.join(experience_titles)}. "
        summary += f"Education: {', '.join(education)}."
        
        return summary


# Global agent instance
resume_parser_agent = ResumeParserAgent()
