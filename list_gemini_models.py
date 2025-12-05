"""
List available Gemini models.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

def list_models():
    """List all available Gemini models."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment variables")
        return
    
    genai.configure(api_key=api_key)
    
    print("=" * 70)
    print("Available Gemini Models")
    print("=" * 70)
    
    try:
        models = genai.list_models()
        
        print("\n📋 All available models:")
        for model in models:
            print(f"\n  Name: {model.name}")
            print(f"  Display Name: {model.display_name}")
            print(f"  Description: {model.description}")
            print(f"  Supported Methods: {model.supported_generation_methods}")
            print("-" * 70)
        
        # Find models that support generateContent
        print("\n✅ Models that support generateContent:")
        generate_content_models = [
            m for m in models 
            if 'generateContent' in m.supported_generation_methods
        ]
        
        if generate_content_models:
            for model in generate_content_models:
                print(f"  - {model.name}")
                print(f"    Display: {model.display_name}")
        else:
            print("  No models found that support generateContent")
            
    except Exception as e:
        print(f"Error listing models: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    list_models()
