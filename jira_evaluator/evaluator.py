"""
Main Jira backlog evaluation service.
"""

import json
from typing import Dict, Any, Optional
from jira_evaluator.models import BacklogItem, EvaluationResult, INVESTEvaluation
from jira_evaluator.providers.base import LLMProvider


class JiraEvaluator:
    """Service for evaluating Jira backlog items using LLM."""
    
    def __init__(self, provider: LLMProvider):
        """
        Initialize the evaluator.
        
        Args:
            provider: LLM provider instance
        """
        self.provider = provider
    
    def evaluate(self, backlog_data: Dict[str, Any]) -> EvaluationResult:
        """
        Evaluate a backlog item.
        
        Args:
            backlog_data: Dictionary containing backlog item data
            
        Returns:
            EvaluationResult with comprehensive evaluation
        """
        # Parse backlog item
        backlog_item = BacklogItem(**backlog_data)
        
        # Build evaluation prompt
        prompt = self._build_evaluation_prompt(backlog_item)
        
        # Get LLM response
        llm_response = self.provider.generate(prompt)
        
        # Parse and structure the response
        evaluation = self._parse_evaluation(backlog_item, llm_response)
        
        return evaluation
    
    def _build_evaluation_prompt(self, item: BacklogItem) -> str:
        """Build the evaluation prompt for the LLM."""
        
        prompt = f"""You are an expert product manager and agile coach evaluating a Jira backlog item. 
Please evaluate the following backlog item comprehensively:

TITLE: {item.title}

DESCRIPTION:
{item.description or "Not provided"}

BUSINESS BACKGROUND:
{item.business_background or "Not provided"}

BUSINESS VALUE:
{item.business_value or "Not provided"}

ACCEPTANCE CRITERIA:
{item.acceptance_criteria or "Not provided"}

Please provide a comprehensive evaluation in JSON format with the following structure:
{{
    "has_business_background": true/false,
    "has_business_value": true/false,
    "has_acceptance_criteria": true/false,
    "business_background_quality": "Brief assessment of quality or 'Not provided'",
    "business_value_quality": "Brief assessment of quality or 'Not provided'",
    "acceptance_criteria_quality": "Brief assessment of quality or 'Not provided'",
    "invest_evaluation": {{
        "independent": true/false,
        "negotiable": true/false,
        "valuable": true/false,
        "estimable": true/false,
        "small": true/false,
        "testable": true/false,
        "independent_reason": "Brief explanation",
        "negotiable_reason": "Brief explanation",
        "valuable_reason": "Brief explanation",
        "estimable_reason": "Brief explanation",
        "small_reason": "Brief explanation",
        "testable_reason": "Brief explanation"
    }},
    "overall_score": 0.0-1.0,
    "recommendations": ["Recommendation 1", "Recommendation 2", ...]
}}

INVEST Principle Guidelines:
- Independent: Can this story be developed independently without dependencies?
- Negotiable: Can details be negotiated between stakeholders?
- Valuable: Does it deliver value to users/stakeholders?
- Estimable: Can the team estimate effort required?
- Small: Is it appropriately sized (not too large)?
- Testable: Can it be tested to verify completion?

Please be thorough and provide actionable feedback. Return ONLY valid JSON, no additional text."""

        return prompt
    
    def _parse_evaluation(
        self, 
        backlog_item: BacklogItem, 
        llm_response: str
    ) -> EvaluationResult:
        """Parse LLM response into EvaluationResult."""
        
        try:
            # Try to extract JSON from response (in case LLM adds extra text)
            json_start = llm_response.find('{')
            json_end = llm_response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON found in LLM response")
            
            json_str = llm_response[json_start:json_end]
            parsed = json.loads(json_str)
            
            # Build INVEST evaluation
            invest_data = parsed.get("invest_evaluation", {})
            invest_evaluation = INVESTEvaluation(
                independent=invest_data.get("independent", False),
                negotiable=invest_data.get("negotiable", False),
                valuable=invest_data.get("valuable", False),
                estimable=invest_data.get("estimable", False),
                small=invest_data.get("small", False),
                testable=invest_data.get("testable", False),
                independent_reason=invest_data.get("independent_reason"),
                negotiable_reason=invest_data.get("negotiable_reason"),
                valuable_reason=invest_data.get("valuable_reason"),
                estimable_reason=invest_data.get("estimable_reason"),
                small_reason=invest_data.get("small_reason"),
                testable_reason=invest_data.get("testable_reason"),
            )
            
            # Build main evaluation result
            result = EvaluationResult(
                backlog_item=backlog_item,
                has_business_background=parsed.get("has_business_background", False),
                has_business_value=parsed.get("has_business_value", False),
                has_acceptance_criteria=parsed.get("has_acceptance_criteria", False),
                business_background_quality=parsed.get("business_background_quality"),
                business_value_quality=parsed.get("business_value_quality"),
                acceptance_criteria_quality=parsed.get("acceptance_criteria_quality"),
                invest_evaluation=invest_evaluation,
                overall_score=float(parsed.get("overall_score", 0.0)),
                recommendations=parsed.get("recommendations", []),
                raw_llm_response=llm_response
            )
            
            return result
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # Fallback: create a basic evaluation if parsing fails
            return EvaluationResult(
                backlog_item=backlog_item,
                has_business_background=bool(backlog_item.business_background),
                has_business_value=bool(backlog_item.business_value),
                has_acceptance_criteria=bool(backlog_item.acceptance_criteria),
                overall_score=0.5,
                recommendations=[
                    f"Failed to parse LLM response: {str(e)}",
                    "Please review the raw_llm_response field for details."
                ],
                raw_llm_response=llm_response
            )

