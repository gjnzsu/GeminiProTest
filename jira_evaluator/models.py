"""
Data models for Jira backlog evaluation.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class BacklogItem(BaseModel):
    """Represents a Jira backlog item to be evaluated."""
    
    title: str = Field(..., description="Title of the backlog item")
    description: Optional[str] = Field(None, description="Description/user story")
    acceptance_criteria: Optional[str] = Field(None, description="Acceptance criteria")
    business_value: Optional[str] = Field(None, description="Business value statement")
    business_background: Optional[str] = Field(None, description="Business background/context")
    additional_fields: Optional[Dict[str, Any]] = Field(None, description="Any additional fields")


class INVESTEvaluation(BaseModel):
    """Evaluation results for INVEST principle."""
    
    independent: bool = Field(..., description="Is the story independent?")
    negotiable: bool = Field(..., description="Is the story negotiable?")
    valuable: bool = Field(..., description="Is the story valuable?")
    estimable: bool = Field(..., description="Is the story estimable?")
    small: bool = Field(..., description="Is the story appropriately sized?")
    testable: bool = Field(..., description="Is the story testable?")
    
    independent_reason: Optional[str] = Field(None, description="Reasoning for independent evaluation")
    negotiable_reason: Optional[str] = Field(None, description="Reasoning for negotiable evaluation")
    valuable_reason: Optional[str] = Field(None, description="Reasoning for valuable evaluation")
    estimable_reason: Optional[str] = Field(None, description="Reasoning for estimable evaluation")
    small_reason: Optional[str] = Field(None, description="Reasoning for small evaluation")
    testable_reason: Optional[str] = Field(None, description="Reasoning for testable evaluation")


class EvaluationResult(BaseModel):
    """Complete evaluation result for a backlog item."""
    
    backlog_item: BacklogItem = Field(..., description="The evaluated backlog item")
    
    has_business_background: bool = Field(..., description="Whether business background is present")
    has_business_value: bool = Field(..., description="Whether business value is present")
    has_acceptance_criteria: bool = Field(..., description="Whether acceptance criteria are present")
    
    business_background_quality: Optional[str] = Field(None, description="Quality assessment of business background")
    business_value_quality: Optional[str] = Field(None, description="Quality assessment of business value")
    acceptance_criteria_quality: Optional[str] = Field(None, description="Quality assessment of acceptance criteria")
    
    invest_evaluation: Optional[INVESTEvaluation] = Field(None, description="INVEST principle evaluation")
    
    overall_score: float = Field(..., ge=0.0, le=1.0, description="Overall quality score (0-1)")
    recommendations: list[str] = Field(default_factory=list, description="Recommendations for improvement")
    
    raw_llm_response: Optional[str] = Field(None, description="Raw response from LLM for debugging")


class AgentEvaluationResult(EvaluationResult):
    """Extended evaluation result with agent framework details."""
    
    agent_results: Dict[str, Any] = Field(default_factory=dict, description="Detailed results from each agent")
    execution_metadata: Dict[str, Any] = Field(default_factory=dict, description="Execution metadata (timing, agents used, etc.)")
    component_scores: Dict[str, float] = Field(default_factory=dict, description="Scores for individual components")
    quality_grade: Optional[str] = Field(None, description="Letter grade (A-F)")
    quality_level: Optional[str] = Field(None, description="Quality level description")

