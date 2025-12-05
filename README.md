# Jira Backlog Evaluation Service

A service that uses LLM models to evaluate Jira backlog items for completeness and quality. The service checks for:

- Business background
- Business value
- Acceptance criteria readiness
- INVEST principle compliance for user stories

## Features

- **Flexible LLM Integration**: Designed to support multiple LLM providers (currently Gemini, easily extensible)
- **Comprehensive Evaluation**: Checks multiple aspects of backlog item quality
- **INVEST Principle Validation**: Ensures user stories meet industry best practices
- **Jira Integration**: Fetch backlog items directly from Jira
- **Proxy Support**: Works behind corporate firewalls/proxies
- **Auto Model Fallback**: Automatically tries alternative models if one isn't available

## Quick Start

For a quick setup guide, see [QUICK_START.md](QUICK_START.md)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your Gemini API key (choose one method):

   **Method 1: Using .env file (Recommended)**
   ```bash
   # Copy the template file
   cp env.template .env
   
   # Edit .env and replace 'your_gemini_api_key_here' with your actual API key
   # On Windows PowerShell:
   notepad .env
   # On Linux/Mac:
   nano .env
   ```
   
   **Method 2: Set environment variable directly**
   ```bash
   # Windows PowerShell:
   $env:GEMINI_API_KEY="your_actual_api_key_here"
   
   # Windows CMD:
   set GEMINI_API_KEY=your_actual_api_key_here
   
   # Linux/Mac:
   export GEMINI_API_KEY=your_actual_api_key_here
   ```
   
   **Method 3: Pass API key directly in code**
   ```python
   provider = GeminiProvider(api_key="your_actual_api_key_here")
   ```
   
   > **Note:** Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   
   **Important:** If you're behind a firewall/proxy, also add:
   ```env
   HTTPS_PROXY=http://127.0.0.1:7897
   HTTP_PROXY=http://127.0.0.1:7897
   ```
   (Replace with your actual proxy port)
   
   **Model Configuration:** Use latest models (gemini-pro is deprecated):
   ```env
   GEMINI_MODEL=gemini-2.5-flash
   ```
   Run `python list_gemini_models.py` to see all available models.

Or install as a package:
```bash
pip install -e .
```

## Usage

### Command Line Interface

Evaluate a backlog item from a JSON file:
```bash
python -m jira_evaluator.cli sample_backlog_item.json
```

Or use interactive mode:
```bash
python -m jira_evaluator.cli --interactive
```

Save results to a file:
```bash
python -m jira_evaluator.cli sample_backlog_item.json --output results.json
```

### Python API

```python
from jira_evaluator import JiraEvaluator
from jira_evaluator.providers import GeminiProvider
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize the evaluator
provider = GeminiProvider(api_key=os.getenv("GEMINI_API_KEY"))
evaluator = JiraEvaluator(provider=provider)

# Evaluate a backlog item
result = evaluator.evaluate({
    "title": "User Story Title",
    "description": "As a user, I want to...",
    "acceptance_criteria": "...",
    "business_value": "...",
    "business_background": "..."
})

# Access results
print(f"Overall Score: {result.overall_score:.1%}")
print(f"Has Business Background: {result.has_business_background}")
print(f"INVEST - Independent: {result.invest_evaluation.independent}")
for recommendation in result.recommendations:
    print(f"- {recommendation}")
```

### Example Script

See `example.py` for a complete example:
```bash
python example.py
```

## INVEST Principle

The service evaluates user stories against the INVEST criteria:
- **I**ndependent
- **N**egotiable
- **V**aluable
- **E**stimable
- **S**mall
- **T**estable

## Architecture

The service uses a provider pattern to allow easy integration of different LLM models:
- `LLMProvider` - Abstract base class for LLM providers
- `GeminiProvider` - Google Gemini implementation
- `JiraEvaluator` - Main evaluation service

### Adding New LLM Providers

To add support for another LLM provider, simply implement the `LLMProvider` interface:

```python
from jira_evaluator.providers.base import LLMProvider

class MyLLMProvider(LLMProvider):
    def generate(self, prompt: str, temperature: Optional[float] = None) -> str:
        # Your implementation here
        pass
    
    def get_model_name(self) -> str:
        return "my-model-name"
```

Then use it with the evaluator:
```python
provider = MyLLMProvider(...)
evaluator = JiraEvaluator(provider=provider)
```

## Project Structure

```
jira_evaluator/
├── __init__.py          # Package initialization
├── models.py            # Data models (BacklogItem, EvaluationResult, etc.)
├── evaluator.py         # Main evaluation service
├── cli.py               # Command-line interface
└── providers/
    ├── __init__.py
    ├── base.py          # LLMProvider abstract base class
    └── gemini.py        # Gemini implementation
```

## Requirements

- Python 3.8+
- google-generativeai (for Gemini)
- pydantic (for data validation)
- python-dotenv (for environment variables)

