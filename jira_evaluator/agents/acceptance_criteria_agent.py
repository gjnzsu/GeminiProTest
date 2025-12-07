"""
Acceptance Criteria Evaluator Agent.
"""

from typing import Any, Dict
import time
from jira_evaluator.agents.agent_base import (
    Agent,
    AgentRole,
    AgentCapability,
    AgentContext,
    AgentResponse,
    ThoughtStep
)
from jira_evaluator.core.tools import TextAnalysisTool


class AcceptanceCriteriaAgent(Agent):
    """Agent specialized in evaluating acceptance criteria quality."""
    
    def __init__(self, llm_provider: Any = None):
        """
        Initialize the Acceptance Criteria Agent.
        
        Args:
            llm_provider: LLM provider for generation
        """
        super().__init__(
            name="AcceptanceCriteriaAgent",
            role=AgentRole.QUALITY_ASSESSOR,
            capabilities=[
                AgentCapability.EVALUATE,
                AgentCapability.VALIDATE,
                AgentCapability.REASON
            ],
            llm_provider=llm_provider
        )
        
        self.text_tool = TextAnalysisTool()
    
    def execute(
        self,
        task: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Execute acceptance criteria evaluation.
        
        Args:
            task: Task description
            context: Shared agent context
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with evaluation results
        """
        start_time = time.time()
        backlog_item = context.backlog_item
        
        acceptance_criteria = backlog_item.get("acceptance_criteria", "")
        
        # Analyze acceptance criteria
        ac_analysis = self.text_tool.execute(
            text=acceptance_criteria,
            criteria=["length", "clarity", "completeness"]
        )
        
        # Evaluate SMART criteria
        smart_eval = self._evaluate_smart(acceptance_criteria)
        
        # Check for testability
        testability = self._check_testability(acceptance_criteria)
        
        # Build reasoning trace
        thought_steps = [
            ThoughtStep(
                step_number=1,
                thought="Analyzing acceptance criteria structure and content",
                reasoning=f"Found {ac_analysis.get('word_count', 0)} words with clarity score {ac_analysis.get('scores', {}).get('clarity', 0):.2f}",
                confidence=0.9
            ),
            ThoughtStep(
                step_number=2,
                thought="Evaluating SMART characteristics",
                reasoning=f"Specific: {smart_eval['specific']}, Measurable: {smart_eval['measurable']}, Testable: {testability['is_testable']}",
                confidence=0.85
            ),
            ThoughtStep(
                step_number=3,
                thought="Identifying gaps and improvement areas",
                reasoning="Checking for common issues like ambiguity, missing edge cases, unclear success criteria",
                confidence=0.8
            )
        ]
        
        # Build result
        result = {
            "has_acceptance_criteria": bool(acceptance_criteria.strip()),
            "acceptance_criteria_quality": self._assess_quality(ac_analysis, smart_eval, testability),
            "analysis": ac_analysis,
            "smart_evaluation": smart_eval,
            "testability": testability,
            "issues": self._identify_issues(ac_analysis, smart_eval, testability),
            "strengths": self._identify_strengths(ac_analysis, smart_eval, testability)
        }
        
        # Calculate confidence
        confidence = (
            ac_analysis.get("scores", {}).get("completeness", 0.5) +
            (1.0 if smart_eval["specific"] else 0.0) +
            (1.0 if testability["is_testable"] else 0.0)
        ) / 3.0
        
        execution_time = (time.time() - start_time) * 1000
        
        return AgentResponse(
            agent_name=self.name,
            result=result,
            reasoning_trace=thought_steps,
            confidence=confidence,
            metadata={
                "analyzed_fields": ["acceptance_criteria"],
                "smart_scores": smart_eval
            },
            execution_time_ms=execution_time
        )
    
    def _evaluate_smart(self, criteria: str) -> Dict[str, bool]:
        """Evaluate SMART characteristics."""
        criteria_lower = criteria.lower()
        
        # Simple heuristics for SMART evaluation
        specific = any(word in criteria_lower for word in ["must", "should", "will", "shall"])
        measurable = any(word in criteria_lower for word in ["number", "count", "percentage", "%", "time", "seconds", "minutes"])
        achievable = len(criteria.split()) > 10  # Has enough detail
        relevant = bool(criteria.strip())  # Has content
        time_bound = any(word in criteria_lower for word in ["when", "after", "before", "within"])
        
        return {
            "specific": specific,
            "measurable": measurable,
            "achievable": achievable,
            "relevant": relevant,
            "time_bound": time_bound
        }
    
    def _check_testability(self, criteria: str) -> Dict[str, Any]:
        """Check if criteria are testable."""
        criteria_lower = criteria.lower()
        
        # Look for testability indicators
        has_verification_words = any(
            word in criteria_lower
            for word in ["verify", "test", "check", "validate", "confirm", "ensure"]
        )
        
        has_observable_outcomes = any(
            word in criteria_lower
            for word in ["display", "show", "return", "save", "update", "create", "delete"]
        )
        
        # Check for numbered criteria (often more testable)
        has_numbered_items = any(char.isdigit() for char in criteria[:50])
        
        is_testable = has_verification_words or has_observable_outcomes or has_numbered_items
        
        return {
            "is_testable": is_testable,
            "has_verification_words": has_verification_words,
            "has_observable_outcomes": has_observable_outcomes,
            "has_numbered_items": has_numbered_items
        }
    
    def _assess_quality(
        self,
        analysis: Dict[str, Any],
        smart_eval: Dict[str, bool],
        testability: Dict[str, Any]
    ) -> str:
        """Assess overall quality."""
        if not analysis.get("has_content"):
            return "Not provided"
        
        smart_score = sum(smart_eval.values()) / len(smart_eval)
        text_score = sum(analysis.get("scores", {}).values()) / max(len(analysis.get("scores", {})), 1)
        testable_score = 1.0 if testability["is_testable"] else 0.0
        
        overall = (smart_score + text_score + testable_score) / 3.0
        
        if overall >= 0.8:
            return "Excellent - SMART, testable, and comprehensive"
        elif overall >= 0.6:
            return "Good - clear but could be more specific"
        elif overall >= 0.4:
            return "Fair - lacks clarity or testability"
        else:
            return "Poor - vague or incomplete"
    
    def _identify_issues(
        self,
        analysis: Dict[str, Any],
        smart_eval: Dict[str, bool],
        testability: Dict[str, Any]
    ) -> list:
        """Identify issues."""
        issues = []
        
        if not analysis.get("has_content"):
            issues.append("Acceptance criteria are missing")
            return issues
        
        if not smart_eval["specific"]:
            issues.append("Criteria lack specificity (use 'must', 'should', 'will')")
        
        if not smart_eval["measurable"]:
            issues.append("Criteria are not measurable (add quantifiable outcomes)")
        
        if not testability["is_testable"]:
            issues.append("Criteria may be difficult to test")
        
        if analysis.get("word_count", 0) < 20:
            issues.append("Criteria are too brief")
        
        if not testability["has_numbered_items"]:
            issues.append("Consider numbering criteria for clarity")
        
        return issues
    
    def _identify_strengths(
        self,
        analysis: Dict[str, Any],
        smart_eval: Dict[str, bool],
        testability: Dict[str, Any]
    ) -> list:
        """Identify strengths."""
        strengths = []
        
        if smart_eval["specific"]:
            strengths.append("Criteria are specific and clear")
        
        if smart_eval["measurable"]:
            strengths.append("Criteria include measurable outcomes")
        
        if testability["is_testable"]:
            strengths.append("Criteria are testable")
        
        if testability["has_numbered_items"]:
            strengths.append("Well-organized with numbered items")
        
        if analysis.get("word_count", 0) > 50:
            strengths.append("Comprehensive coverage")
        
        return strengths
