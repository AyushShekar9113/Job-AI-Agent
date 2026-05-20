"""Groq LLM Service for AI operations"""

from groq import Groq
from app.config import settings
from app.utils.logger import get_logger
from typing import Optional, Dict, Any
import json

logger = get_logger(__name__)


class GroqService:
    """Service for interacting with Groq LLM API"""
    
    def __init__(self):
        """Initialize Groq client"""
        self.client = Groq(api_key=settings.groq_api_key)
        self.reasoning_model = settings.groq_reasoning_model
        self.fast_model = settings.groq_fast_model
        self.max_tokens = settings.groq_max_tokens
        self.temperature = settings.groq_temperature
    
    async def generate_text(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate text using Groq LLM
        
        Args:
            prompt: User prompt
            model: Model to use (defaults to reasoning model)
            temperature: Temperature for generation
            max_tokens: Maximum tokens to generate
            system_prompt: Optional system prompt
        
        Returns:
            Generated text
        """
        try:
            messages = []
            
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            response = self.client.chat.completions.create(
                model=model or self.reasoning_model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens
            )
            
            result = response.choices[0].message.content
            logger.info(f"Generated text with model {model or self.reasoning_model}")
            
            return result
        
        except Exception as e:
            logger.error(f"Error generating text with Groq: {e}")
            raise
    
    async def generate_structured(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate structured JSON output using Groq LLM
        
        Args:
            prompt: User prompt (should request JSON output)
            model: Model to use
            system_prompt: Optional system prompt
        
        Returns:
            Parsed JSON dictionary
        """
        try:
            text_response = await self.generate_text(
                prompt=prompt,
                model=model,
                system_prompt=system_prompt
            )
            
            logger.info(f"Raw LLM response: {text_response}")
            
            if not text_response:
                raise ValueError("Received empty response from LLM")

            # Extract JSON using regex to handle markdown blocks and surrounding text
            import re
            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text_response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find the first '{' and last '}' if no markdown blocks
                json_match = re.search(r"(\{.*\})", text_response, re.DOTALL)
                if json_match:
                    json_str = json_match.group(1)
                else:
                    json_str = text_response
            
            # Parse JSON
            try:
                result = json.loads(json_str)
                logger.info("Successfully parsed structured JSON response")
                return result
            except json.JSONDecodeError:
                # Last ditch effort: try cleaning up common issues
                logger.warning(f"Initial JSON parse failed, attempting cleanup. String was: {json_str[:200]}...")
                # Sometimes models output single quotes or trailing commas, but let's just stick to standard json first
                # If strictly needed, we could use a loose parser here, but let's re-raise for now with context
                raise

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from Groq response: {e}")
            logger.error(f"Processed JSON string was: {json_str if 'json_str' in locals() else 'Not found'}")
            raise ValueError(f"Invalid JSON response from LLM: {e}")
        
        except Exception as e:
            logger.error(f"Error generating structured output: {e}")
            raise
    
    async def summarize(
        self,
        text: str,
        max_length: int = 200
    ) -> str:
        """
        Summarize text using fast model
        
        Args:
            text: Text to summarize
            max_length: Maximum length of summary in words
        
        Returns:
            Summary text
        """
        try:
            prompt = f"Summarize the following text in {max_length} words or less:\n\n{text}"
            
            summary = await self.generate_text(
                prompt=prompt,
                model=self.fast_model,
                max_tokens=max_length * 2  # Approximate tokens
            )
            
            logger.info("Generated summary")
            return summary
        
        except Exception as e:
            logger.error(f"Error summarizing text: {e}")
            raise


# Global service instance
groq_service = GroqService()
