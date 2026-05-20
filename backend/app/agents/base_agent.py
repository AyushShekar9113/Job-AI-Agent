"""Base agent class for all AI agents"""

from abc import ABC, abstractmethod
from typing import Any, Dict
from app.utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all AI agents"""
    
    def __init__(self, name: str):
        """
        Initialize base agent
        
        Args:
            name: Agent name
        """
        self.name = name
        self.logger = get_logger(f"agent.{name}")
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """
        Execute agent's main task
        
        Returns:
            Agent execution result
        """
        pass
    
    def log_activity(self, activity: str, details: Dict[str, Any] = None):
        """
        Log agent activity
        
        Args:
            activity: Activity description
            details: Optional activity details
        """
        log_message = f"[{self.name}] {activity}"
        
        if details:
            log_message += f" | Details: {details}"
        
        self.logger.info(log_message)
    
    def log_error(self, error: str, exception: Exception = None):
        """
        Log agent error
        
        Args:
            error: Error description
            exception: Optional exception object
        """
        log_message = f"[{self.name}] ERROR: {error}"
        
        if exception:
            log_message += f" | Exception: {str(exception)}"
        
        self.logger.error(log_message)
