"""
Business Context Analyzer Agent.
"""

from typing import Any, Dict
import json
import time
from jira_evaluator.agents.agent_base import (
    Agent,
    AgentRole,
    AgentCapability,
    AgentContext,
    AgentResponse,
    ThoughtStep
)
from jira_evaluator.core.reasoning import ChainOfThought
from jira_evaluator.core.tools import TextAnalysisTool


class BusinessContextAgent(Agent):
    """Agent specialized in analyzing business background and value."""
    
    def __init__(self, llm_provider: Any = None):
        """
        Initialize the Business Context Agent.
        
        Args:
            llm_provider: LLM provider for generation
        """
        super().__init__(
            name="BusinessContextAgent",
            role=AgentRole.BUSINESS_ANALYST,
            capabilities=[
                AgentCapability.ANALYZE,
                AgentCapability.REASON,
                AgentCapability.EVALUATE
            ],
            llm_provider=llm_provider
        )
        
        self.cot = ChainOfThought(llm_provider)
        self.text_tool = TextAnalysisTool()
    
    def execute(
        self,
        task: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Execute business context analysis.
        
        Args:
            task: Task description
            context: Shared agent context
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with analysis results
        """
        start_time = time.time()
        backlog_item = context.backlog_item
        
        # Extract business fields
        business_background = backlog_item.get("business_background", "")
        business_value = backlog_item.get("business_value", "")
        
        # Analyze using tools
        bg_analysis = self.text_tool.execute(
            text=business_background,
            criteria=["length", "clarity", "completeness"]
        )
        
        bv_analysis = self.text_tool.execute(
            text=business_value,
            criteria=["length", "clarity", "completeness"]
        )
        
        # Perform chain-of-thought reasoning
        reasoning_result = self.cot.reason(
            problem="Evaluate the quality and completeness of business context",
            context={
                "business_background": business_background,
                "business_value": business_value,
                "bg_analysis": bg_analysis,
                "bv_analysis": bv_analysis
            },
            num_steps=3
        )
        
        # Build result
        result = {
            "has_business_background": bool(business_background.strip()),
            "has_business_value": bool(business_value.strip()),
            "business_background_quality": self._assess_quality(bg_analysis),
            "business_value_quality": self._assess_quality(bv_analysis),
            "business_background_analysis": bg_analysis,
            "business_value_analysis": bv_analysis,
            "issues": self._identify_issues(bg_analysis, bv_analysis),
            "strengths": self._identify_strengths(bg_analysis, bv_analysis)
        }
        
        # Convert reasoning steps to ThoughtSteps
        thought_steps = []
        for i, step in enumerate(reasoning_result.get("steps", []), 1):
            thought_steps.append(ThoughtStep(
                step_number=i,
                thought=step.get("description", ""),
                reasoning=step.get("reasoning", ""),
                confidence=step.get("confidence", 0.8)
            ))
        
        # Calculate confidence
        avg_score = (
            sum(bg_analysis.get("scores", {}).values()) +
            sum(bv_analysis.get("scores", {}).values())
        ) / max(
            len(bg_analysis.get("scores", {})) + len(bv_analysis.get("scores", {})),
            1
        )
        
        execution_time = (time.time() - start_time) * 1000
        
        return AgentResponse(
            agent_name=self.name,
            result=result,
            reasoning_trace=thought_steps,
            confidence=avg_score,
            metadata={
                "analyzed_fields": ["business_background", "business_value"],
                "tool_results": {
                    "background": bg_analysis,
                    "value": bv_analysis
                }
            },
            execution_time_ms=execution_time
        )
    
    def _assess_quality(self, analysis: Dict[str, Any]) -> str:
        """Assess quality based on analysis scores."""
        scores = analysis.get("scores", {})
        if not scores:
            return "Not provided"
        
        avg_score = sum(scores.values()) / len(scores)
        
        if avg_score >= 0.8:
            return "Excellent - comprehensive and clear"
        elif avg_score >= 0.6:
            return "Good - adequate but could be improved"
        elif avg_score >= 0.4:
            return "Fair - lacks detail or clarity"
        else:
            return "Poor - insufficient information"
    
    def _identify_issues(
        self,
        bg_analysis: Dict[str, Any],
        bv_analysis: Dict[str, Any]
    ) -> list:
        """Identify issues in business context."""
        issues = []
        
        bg_scores = bg_analysis.get("scores", {})
        bv_scores = bv_analysis.get("scores", {})
        
        if bg_scores.get("length", 1.0) < 0.5:
            issues.append("Business background is too brief")
        
        if bg_scores.get("completeness", 1.0) < 0.5:
            issues.append("Business background lacks key information (what, why, who)")
        
        if bv_scores.get("length", 1.0) < 0.5:
            issues.append("Business value statement is too brief")
        
        if not bg_analysis.get("has_content"):
            issues.append("Business background is missing")
        
        if not bv_analysis.get("has_content"):
            issues.append("Business value is missing")
        
        return issues
    
    def _identify_strengths(
        self,
        bg_analysis: Dict[str, Any],
        bv_analysis: Dict[str, Any]
    ) -> list:
        """Identify strengths in business context."""
        strengths = []
        
        bg_scores = bg_analysis.get("scores", {})
        bv_scores = bv_analysis.get("scores", {})
        
        if bg_scores.get("completeness", 0) >= 0.7:
            strengths.append("Business background covers key aspects")
        
        if bg_scores.get("clarity", 0) >= 0.7:
            strengths.append("Business background is well-structured")
        
        if bv_scores.get("completeness", 0) >= 0.7:
            strengths.append("Business value is clearly articulated")
        
        if bg_analysis.get("word_count", 0) > 50:
            strengths.append("Detailed business context provided")
        
        return strengths
