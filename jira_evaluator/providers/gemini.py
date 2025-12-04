"""
Google Gemini LLM provider implementation.
"""

import os
from typing import Optional
import google.generativeai as genai
from jira_evaluator.providers.base import LLMProvider


class GeminiProvider(LLMProvider):
    """Google Gemini LLM provider."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = "gemini-pro",
        temperature: float = 0.7
    ):
        """
        Initialize Gemini provider.
        
        Args:
            api_key: Gemini API key (if not provided, will try to get from env)
            model_name: Name of the Gemini model to use
            temperature: Temperature for text generation
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Gemini API key is required. "
                "Provide it as parameter or set GEMINI_API_KEY environment variable."
            )
        
        genai.configure(api_key=self.api_key)
        self.model_name = model_name
        self.temperature = temperature
        self.model = genai.GenerativeModel(model_name)
    
    def generate(self, prompt: str, temperature: Optional[float] = None) -> str:
        """
        Generate a response using Gemini.
        
        Args:
            prompt: The input prompt
            temperature: Optional temperature override
            
        Returns:
            Generated response text
        """
        generation_config = {
            "temperature": temperature if temperature is not None else self.temperature,
        }
        
        response = self.model.generate_content(
            prompt,
            generation_config=generation_config
        )
        
        return response.text
    
    def get_model_name(self) -> str:
        """Get the model name."""
        return self.model_name

