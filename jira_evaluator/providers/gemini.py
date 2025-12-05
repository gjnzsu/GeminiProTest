"""
Google Gemini LLM provider implementation.
"""

import os
import time
from typing import Optional
import google.generativeai as genai
from google.api_core import retry, exceptions
from jira_evaluator.providers.base import LLMProvider


class GeminiProvider(LLMProvider):
    """Google Gemini LLM provider."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        timeout: Optional[float] = None,
        max_retries: int = 3
    ):
        """
        Initialize Gemini provider.
        
        Args:
            api_key: Gemini API key (if not provided, will try to get from env)
            model_name: Name of the Gemini model to use (default: from env or gemini-1.5-flash)
            temperature: Temperature for text generation
            timeout: Request timeout in seconds (default: 120)
            max_retries: Maximum number of retry attempts (default: 3)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Gemini API key is required. "
                "Provide it as parameter or set GEMINI_API_KEY environment variable."
            )
        
        # Configure with timeout
        self.timeout = timeout or float(os.getenv("GEMINI_TIMEOUT", "120"))
        self.max_retries = max_retries
        
        # Configure proxy if available
        proxy_url = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY") or os.getenv("http_proxy") or os.getenv("https_proxy")
        if proxy_url:
            print(f"🔗 Using proxy: {proxy_url}")
            # Set proxy environment for google-generativeai
            import os as os_module
            if not os_module.getenv("HTTP_PROXY"):
                os_module.environ["HTTP_PROXY"] = proxy_url
            if not os_module.getenv("HTTPS_PROXY"):
                os_module.environ["HTTPS_PROXY"] = proxy_url
        
        genai.configure(api_key=self.api_key)
        
        # Determine model name - try env var, then parameter, then default
        self.model_name = (
            model_name or 
            os.getenv("GEMINI_MODEL") or 
            "gemini-1.5-flash"  # Updated default model
        )
        self.temperature = temperature
        
        # Create model with automatic fallback
        try:
            self.model = genai.GenerativeModel(self.model_name)
            print(f"✓ Using Gemini model: {self.model_name}")
        except Exception as e:
            # If model not found, try alternatives automatically
            error_msg = str(e)
            if "not found" in error_msg.lower() or "404" in error_msg:
                print(f"⚠️  Model '{self.model_name}' not found. Trying alternative models...")
                
                # Try common alternatives in order
                alternatives = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
                model_found = False
                
                for alt_model in alternatives:
                    if alt_model != self.model_name:
                        try:
                            print(f"   Trying {alt_model}...")
                            self.model = genai.GenerativeModel(alt_model)
                            self.model_name = alt_model
                            print(f"✓ Successfully using model: {alt_model}")
                            model_found = True
                            break
                        except Exception:
                            continue
                
                if not model_found:
                    # Last resort: try to list available models
                    try:
                        models = genai.list_models()
                        available = [
                            m.name.split('/')[-1] 
                            for m in models 
                            if 'generateContent' in m.supported_generation_methods
                            and 'gemini' in m.name.lower()
                        ]
                        if available:
                            suggested = available[0]
                            print(f"💡 Trying available model: {suggested}")
                            self.model = genai.GenerativeModel(suggested)
                            self.model_name = suggested
                            print(f"✓ Successfully using model: {suggested}")
                        else:
                            raise ValueError(
                                f"Could not find any available Gemini models. "
                                f"Run 'python list_gemini_models.py' to see available models."
                            )
                    except Exception as list_error:
                        raise ValueError(
                            f"Model '{self.model_name}' not found and could not determine alternatives. "
                            f"Error: {error_msg}. "
                            f"Try updating GEMINI_MODEL in your .env file to 'gemini-1.5-flash' or 'gemini-1.5-pro'"
                        )
            else:
                raise
    
    def generate(self, prompt: str, temperature: Optional[float] = None) -> str:
        """
        Generate a response using Gemini with retry logic.
        
        Args:
            prompt: The input prompt
            temperature: Optional temperature override
            
        Returns:
            Generated response text
        """
        generation_config = {
            "temperature": temperature if temperature is not None else self.temperature,
        }
        
        # Retry logic with exponential backoff
        last_exception = None
        for attempt in range(self.max_retries):
            try:
                print(f"🔄 Attempting Gemini API call (attempt {attempt + 1}/{self.max_retries})...")
                
                response = self.model.generate_content(
                    prompt,
                    generation_config=generation_config
                )
                
                print("✓ Successfully received response from Gemini")
                return response.text
                
            except exceptions.RetryError as e:
                last_exception = e
                error_msg = str(e)
                print(f"⚠️  Retry error (attempt {attempt + 1}/{self.max_retries}): {error_msg}")
                
                # Check if it's a timeout/connection error
                if "timeout" in error_msg.lower() or "failed to connect" in error_msg.lower():
                    if attempt < self.max_retries - 1:
                        wait_time = (2 ** attempt) * 2  # Exponential backoff: 2s, 4s, 8s
                        print(f"   Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                    else:
                        raise ConnectionError(
                            f"Failed to connect to Gemini API after {self.max_retries} attempts. "
                            f"Last error: {error_msg}\n"
                            f"Troubleshooting:\n"
                            f"1. Check your internet connection\n"
                            f"2. Verify firewall/proxy settings\n"
                            f"3. Try disabling IPv6 if enabled\n"
                            f"4. Increase timeout: GEMINI_TIMEOUT=180"
                        )
                else:
                    raise
                    
            except Exception as e:
                last_exception = e
                error_msg = str(e)
                print(f"❌ Error: {error_msg}")
                
                # For non-retryable errors, raise immediately
                if "quota" in error_msg.lower() or "permission" in error_msg.lower():
                    raise ValueError(f"API error: {error_msg}")
                
                # For connection errors, retry
                if attempt < self.max_retries - 1:
                    wait_time = (2 ** attempt) * 2
                    print(f"   Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise
        
        # If we get here, all retries failed
        raise ConnectionError(
            f"Failed to generate response after {self.max_retries} attempts. "
            f"Last error: {last_exception}"
        )
    
    def get_model_name(self) -> str:
        """Get the model name."""
        return self.model_name

