"""
Base class for LLM providers.
"""

from abc import ABC, abstractmethod
from typing import Optional


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str, temperature: Optional[float] = None) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The input prompt
            temperature: Optional temperature setting for generation
            
        Returns:
            The generated response text
        """
        pass
    
    @abstractmethod
    def get_model_name(self) -> str:
        """
        Get the name of the model being used.
        
        Returns:
            Model name string
        """
        pass

