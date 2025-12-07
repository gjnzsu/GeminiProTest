"""
Quality Scorer Agent.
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


class QualityScorerAgent(Agent):
    """Agent specialized in calculating overall quality scores."""
    
    def __init__(self, llm_provider: Any = None):
        """
        Initialize the Quality Scorer Agent.
        
        Args:
            llm_provider: LLM provider for generation
        """
        super().__init__(
            name="QualityScorerAgent",
            role=AgentRole.QUALITY_ASSESSOR,
            capabilities=[
                AgentCapability.SCORE,
                AgentCapability.EVALUATE,
                AgentCapability.REASON
            ],
            llm_provider=llm_provider
        )
        
        # Configurable weights for different aspects
        self.weights = {
            "business_context": 0.25,
            "acceptance_criteria": 0.30,
            "invest_compliance": 0.45
        }
    
    def execute(
        self,
        task: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Execute quality scoring.
        
        Args:
            task: Task description
            context: Shared agent context
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with quality scores
        """
        start_time = time.time()
        
        # Gather results from other agents
        business_context = context.get_state("business_context_result", {})
        ac_evaluation = context.get_state("ac_evaluation_result", {})
        invest_validation = context.get_state("invest_validation_result", {})
        
        # Calculate component scores
        bc_score = self._score_business_context(business_context)
        ac_score = self._score_acceptance_criteria(ac_evaluation)
        invest_score = self._score_invest(invest_validation)
        
        # Calculate weighted overall score
        overall_score = (
            bc_score * self.weights["business_context"] +
            ac_score * self.weights["acceptance_criteria"] +
            invest_score * self.weights["invest_compliance"]
        )
        
        # Build reasoning trace
        thought_steps = [
            ThoughtStep(
                step_number=1,
                thought="Evaluating business context quality",
                reasoning=f"Business context score: {bc_score:.2f} (weight: {self.weights['business_context']})",
                confidence=0.9
            ),
            ThoughtStep(
                step_number=2,
                thought="Evaluating acceptance criteria quality",
                reasoning=f"Acceptance criteria score: {ac_score:.2f} (weight: {self.weights['acceptance_criteria']})",
                confidence=0.9
            ),
            ThoughtStep(
                step_number=3,
                thought="Evaluating INVEST compliance",
                reasoning=f"INVEST score: {invest_score:.2f} (weight: {self.weights['invest_compliance']})",
                confidence=0.85
            ),
            ThoughtStep(
                step_number=4,
                thought="Calculating weighted overall quality score",
                reasoning=f"Overall score: {overall_score:.2f} based on weighted components",
                confidence=0.9
            )
        ]
        
        # Determine quality grade
        grade = self._calculate_grade(overall_score)
        
        # Build result
        result = {
            "overall_score": overall_score,
            "component_scores": {
                "business_context": bc_score,
                "acceptance_criteria": ac_score,
                "invest_compliance": invest_score
            },
            "weights": self.weights,
            "grade": grade,
            "quality_level": self._get_quality_level(overall_score)
        }
        
        execution_time = (time.time() - start_time) * 1000
        
        return AgentResponse(
            agent_name=self.name,
            result=result,
            reasoning_trace=thought_steps,
            confidence=0.9,
            metadata={
                "scoring_method": "weighted_average",
                "components_evaluated": 3
            },
            execution_time_ms=execution_time
        )
    
    def _score_business_context(self, business_context: Dict[str, Any]) -> float:
        """Score business context quality."""
        if not business_context:
            return 0.5
        
        result = business_context.get("result", {})
        
        # Base score on presence
        score = 0.0
        
        if result.get("has_business_background"):
            score += 0.5
        
        if result.get("has_business_value"):
            score += 0.5
        
        # Adjust based on quality
        bg_quality = result.get("business_background_quality", "")
        bv_quality = result.get("business_value_quality", "")
        
        if "excellent" in bg_quality.lower():
            score = min(1.0, score + 0.2)
        elif "poor" in bg_quality.lower():
            score = max(0.0, score - 0.2)
        
        if "excellent" in bv_quality.lower():
            score = min(1.0, score + 0.2)
        elif "poor" in bv_quality.lower():
            score = max(0.0, score - 0.2)
        
        return max(0.0, min(1.0, score))
    
    def _score_acceptance_criteria(self, ac_evaluation: Dict[str, Any]) -> float:
        """Score acceptance criteria quality."""
        if not ac_evaluation:
            return 0.5
        
        result = ac_evaluation.get("result", {})
        
        # Base score
        if not result.get("has_acceptance_criteria"):
            return 0.0
        
        score = 0.3  # Base for having AC
        
        # SMART evaluation
        smart_eval = result.get("smart_evaluation", {})
        smart_score = sum(1 for v in smart_eval.values() if v) / max(len(smart_eval), 1)
        score += smart_score * 0.4
        
        # Testability
        testability = result.get("testability", {})
        if testability.get("is_testable"):
            score += 0.3
        
        return max(0.0, min(1.0, score))
    
    def _score_invest(self, invest_validation: Dict[str, Any]) -> float:
        """Score INVEST compliance."""
        if not invest_validation:
            return 0.5
        
        result = invest_validation.get("result", {})
        invest_score = result.get("invest_score", 0.5)
        
        return invest_score
    
    def _calculate_grade(self, score: float) -> str:
        """Calculate letter grade from score."""
        if score >= 0.9:
            return "A"
        elif score >= 0.8:
            return "B"
        elif score >= 0.7:
            return "C"
        elif score >= 0.6:
            return "D"
        else:
            return "F"
    
    def _get_quality_level(self, score: float) -> str:
        """Get quality level description."""
        if score >= 0.9:
            return "Excellent - Ready for development"
        elif score >= 0.8:
            return "Good - Minor improvements recommended"
        elif score >= 0.7:
            return "Fair - Several improvements needed"
        elif score >= 0.6:
            return "Poor - Significant rework required"
        else:
            return "Inadequate - Major issues must be addressed"
