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

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
# Create a .env file with your Gemini API key
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
```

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

