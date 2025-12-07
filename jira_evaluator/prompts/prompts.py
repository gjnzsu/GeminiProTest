"""
Prompt templates for agents.
"""

# Chain-of-thought prompts
COT_EVALUATION_PROMPT = """Let's think through this evaluation step by step.

Problem: {problem}

Context:
{context}

Please provide {num_steps} clear reasoning steps, then a final conclusion.

Format your response as:
Step 1: [Your first thought]
Reasoning: [Why this is important]

Step 2: [Your second thought]
Reasoning: [Why this follows]

...

Conclusion: [Final answer based on the reasoning]
"""

# Self-reflection prompt
REFLECTION_PROMPT = """Please critically reflect on this response to evaluate its quality.

Original Task: {task}

Response:
{response}

Evaluate the response based on these criteria: {criteria}

For each criterion, provide:
1. A score from 0-10
2. Specific strengths
3. Specific weaknesses
4. Suggestions for improvement

Format as JSON.
"""

# Agent-specific prompts
BUSINESS_CONTEXT_PROMPT = """You are an expert business analyst evaluating a Jira backlog item's business context.

Analyze the following:

BUSINESS BACKGROUND:
{business_background}

BUSINESS VALUE:
{business_value}

Evaluate:
1. Is the business background complete and clear?
2. Does it explain the current situation and problem?
3. Is the business value quantifiable and compelling?
4. Are stakeholders and their needs identified?

Provide a detailed analysis with specific recommendations.
"""

ACCEPTANCE_CRITERIA_PROMPT = """You are a quality assurance expert evaluating acceptance criteria.

ACCEPTANCE CRITERIA:
{acceptance_criteria}

Evaluate against SMART criteria:
- Specific: Are the criteria clear and unambiguous?
- Measurable: Can success be objectively measured?
- Achievable: Are the criteria realistic?
- Relevant: Do they relate to the user story?
- Testable: Can they be verified through testing?

Provide specific feedback and improvement suggestions.
"""

INVEST_VALIDATION_PROMPT = """You are an agile coach evaluating a user story against INVEST principles.

USER STORY:
Title: {title}
Description: {description}
Acceptance Criteria: {acceptance_criteria}

Evaluate each INVEST principle:
- Independent: Can it be developed independently?
- Negotiable: Is there flexibility in implementation?
- Valuable: Does it deliver user/business value?
- Estimable: Can the team estimate the effort?
- Small: Is it appropriately sized?
- Testable: Can it be tested?

For each principle, state whether it passes and provide reasoning.
"""

RECOMMENDATION_PROMPT = """You are a product management consultant providing actionable recommendations.

Based on the evaluation findings:
{findings}

Generate prioritized, specific, actionable recommendations to improve this backlog item.

Focus on:
1. Critical missing elements
2. Quality improvements
3. Clarity and testability enhancements
4. INVEST principle compliance

Prioritize by impact and urgency.
"""

# Multi-perspective prompts
PERSPECTIVE_PROMPTS = {
    "product_owner": """Analyze this backlog item from a Product Owner's perspective:
- Is the business value clear?
- Are priorities evident?
- Is it ready for the team?
""",
    
    "developer": """Analyze this backlog item from a Developer's perspective:
- Is it clear what needs to be built?
- Are there enough technical details?
- Can it be estimated?
""",
    
    "tester": """Analyze this backlog item from a QA Tester's perspective:
- Are acceptance criteria testable?
- Are edge cases considered?
- Is the definition of done clear?
""",
    
    "business_stakeholder": """Analyze this backlog item from a Business Stakeholder's perspective:
- Does it align with business goals?
- Is the ROI clear?
- Are risks identified?
""",
    
    "end_user": """Analyze this backlog item from an End User's perspective:
- Will this solve a real problem?
- Is the user experience considered?
- Are user needs prioritized?
"""
}


def format_prompt(template: str, **kwargs) -> str:
    """
    Format a prompt template with variables.
    
    Args:
        template: Prompt template string
        **kwargs: Variables to substitute
        
    Returns:
        Formatted prompt
    """
    return template.format(**kwargs)
