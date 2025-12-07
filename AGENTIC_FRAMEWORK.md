# Agentic Framework Architecture - Quick Reference

## Overview

This project now features a sophisticated **multi-agent framework** for evaluating Jira backlog items. The framework includes 5 specialized agents that collaborate to provide comprehensive, detailed evaluations.

## Quick Start

### Standard Usage (Multi-Agent Framework)

```python
from jira_evaluator import JiraEvaluator
from jira_evaluator.providers import GeminiProvider

provider = GeminiProvider(api_key="your_api_key")
evaluator = JiraEvaluator(provider=provider)  # Agents enabled by default

result = evaluator.evaluate(backlog_item)
print(f"Overall Score: {result.overall_score:.2%}")
print(f"Quality Grade: {result.quality_grade}")
```

### Verbose Mode (See Agent Reasoning)

```python
from jira_evaluator.config import VERBOSE_CONFIG

evaluator = JiraEvaluator(
    provider=provider,
    orchestrator_config=VERBOSE_CONFIG,
    verbose=True
)

result = evaluator.evaluate(backlog_item, return_agent_details=True)

# Access detailed agent results
for agent_name, agent_result in result.agent_results.items():
    print(f"\n{agent_name}:")
    print(f"  Confidence: {agent_result['confidence']}")
    print(f"  Reasoning: {agent_result['reasoning_trace']}")
```

### Legacy Mode (Backward Compatible)

```python
evaluator = JiraEvaluator(provider=provider, use_agents=False)
result = evaluator.evaluate(backlog_item)  # Original LLM-based evaluation
```

## The Five Specialized Agents

1. **Business Context Agent** - Analyzes business background and value
2. **Acceptance Criteria Agent** - Evaluates SMART criteria and testability
3. **INVEST Validator Agent** - Validates all INVEST principles
4. **Recommendation Agent** - Generates prioritized, actionable recommendations
5. **Quality Scorer Agent** - Calculates weighted quality scores and grades

## Key Features

- **Multi-Agent Collaboration**: Agents work together through orchestrated workflows
- **Chain-of-Thought Reasoning**: Transparent reasoning traces for explainability
- **Memory Systems**: Short-term and long-term learning capabilities
- **Tool Framework**: Extensible tools for validation and text analysis
- **Self-Reflection**: Agents can critique their own outputs
- **Backward Compatible**: Existing code continues to work without changes

## Configuration Presets

```python
from jira_evaluator.config import DEFAULT_CONFIG, VERBOSE_CONFIG, MINIMAL_CONFIG

# Default: Balanced performance and features
evaluator = JiraEvaluator(provider, orchestrator_config=DEFAULT_CONFIG)

# Verbose: Full debugging with reflection and memory
evaluator = JiraEvaluator(provider, orchestrator_config=VERBOSE_CONFIG)

# Minimal: Fastest execution with core agents only
evaluator = JiraEvaluator(provider, orchestrator_config=MINIMAL_CONFIG)
```

## Running Examples

```bash
# Run comprehensive examples
python example_agents.py

# Run framework verification tests
python test_framework.py

# Run original example (still works)
python example.py
```

## Architecture

```
JiraEvaluator
    ↓
AgentOrchestrator
    ↓
┌─────────┬─────────┬─────────┬─────────┬─────────┐
│Business │Accept.  │INVEST   │Recomm.  │Quality  │
│Context  │Criteria │Validat. │Agent    │Scorer   │
└─────────┴─────────┴─────────┴─────────┴─────────┘
    ↓                                       ↓
┌─────────┐                          ┌─────────┐
│  Tools  │                          │ Memory  │
└─────────┘                          └─────────┘
```

## New Files

### Core Framework
- `jira_evaluator/agents/` - Agent implementations
- `jira_evaluator/core/` - Tools, memory, reasoning
- `jira_evaluator/config/` - Configuration presets
- `jira_evaluator/prompts/` - Prompt templates

### Examples & Tests
- `example_agents.py` - Multi-agent usage examples
- `test_framework.py` - Framework verification tests

## Extended Evaluation Result

When using `return_agent_details=True`:

```python
result = evaluator.evaluate(backlog_item, return_agent_details=True)

# Standard fields (backward compatible)
result.overall_score          # 0.0-1.0
result.recommendations        # List of recommendations
result.invest_evaluation      # INVEST scores

# New fields (agent framework)
result.quality_grade          # A, B, C, D, or F
result.quality_level          # Description
result.component_scores       # Individual component scores
result.agent_results          # Detailed agent outputs
result.execution_metadata     # Timing and execution info
```

## For More Information

- See `walkthrough.md` for complete architecture documentation
- See `implementation_plan.md` for design decisions
- See original `README.md` for basic usage and setup

## Testing

All framework components have been verified:
- ✓ Agent base classes and orchestration
- ✓ Memory systems (short-term and long-term)
- ✓ Tool framework and execution
- ✓ Context management and message passing
- ✓ All 5 specialized agents

Run `python test_framework.py` to verify your installation.
