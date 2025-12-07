"""
INVEST Principle Validator Agent.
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


class INVESTValidatorAgent(Agent):
    """Agent specialized in validating INVEST principles for user stories."""
    
    def __init__(self, llm_provider: Any = None):
        """
        Initialize the INVEST Validator Agent.
        
        Args:
            llm_provider: LLM provider for generation
        """
        super().__init__(
            name="INVESTValidatorAgent",
            role=AgentRole.TECHNICAL_VALIDATOR,
            capabilities=[
                AgentCapability.VALIDATE,
                AgentCapability.EVALUATE,
                AgentCapability.REASON
            ],
            llm_provider=llm_provider
        )
    
    def execute(
        self,
        task: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Execute INVEST validation.
        
        Args:
            task: Task description
            context: Shared agent context
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with validation results
        """
        start_time = time.time()
        backlog_item = context.backlog_item
        
        # Evaluate each INVEST dimension
        invest_eval = {
            "independent": self._check_independent(backlog_item, context),
            "negotiable": self._check_negotiable(backlog_item),
            "valuable": self._check_valuable(backlog_item),
            "estimable": self._check_estimable(backlog_item),
            "small": self._check_small(backlog_item),
            "testable": self._check_testable(backlog_item)
        }
        
        # Build reasoning trace
        thought_steps = []
        for i, (principle, evaluation) in enumerate(invest_eval.items(), 1):
            thought_steps.append(ThoughtStep(
                step_number=i,
                thought=f"Evaluating {principle.upper()} principle",
                reasoning=evaluation["reason"],
                confidence=evaluation["confidence"]
            ))
        
        # Calculate overall INVEST score
        invest_score = sum(1 for e in invest_eval.values() if e["passes"]) / 6.0
        
        # Build result
        result = {
            "invest_evaluation": {
                "independent": invest_eval["independent"]["passes"],
                "negotiable": invest_eval["negotiable"]["passes"],
                "valuable": invest_eval["valuable"]["passes"],
                "estimable": invest_eval["estimable"]["passes"],
                "small": invest_eval["small"]["passes"],
                "testable": invest_eval["testable"]["passes"],
                "independent_reason": invest_eval["independent"]["reason"],
                "negotiable_reason": invest_eval["negotiable"]["reason"],
                "valuable_reason": invest_eval["valuable"]["reason"],
                "estimable_reason": invest_eval["estimable"]["reason"],
                "small_reason": invest_eval["small"]["reason"],
                "testable_reason": invest_eval["testable"]["reason"]
            },
            "invest_score": invest_score,
            "passed_principles": [k for k, v in invest_eval.items() if v["passes"]],
            "failed_principles": [k for k, v in invest_eval.items() if not v["passes"]]
        }
        
        execution_time = (time.time() - start_time) * 1000
        
        return AgentResponse(
            agent_name=self.name,
            result=result,
            reasoning_trace=thought_steps,
            confidence=invest_score,
            metadata={
                "framework": "INVEST",
                "principles_evaluated": 6
            },
            execution_time_ms=execution_time
        )
    
    def _check_independent(
        self,
        item: Dict[str, Any],
        context: AgentContext
    ) -> Dict[str, Any]:
        """Check if story is independent."""
        description = item.get("description", "").lower()
        
        # Look for dependency indicators
        dependency_words = ["depends on", "requires", "after", "before", "blocked by", "waiting for"]
        has_dependencies = any(word in description for word in dependency_words)
        
        # Check context for related items
        related_items = context.get_state("related_items", [])
        has_many_relations = len(related_items) > 3
        
        passes = not has_dependencies and not has_many_relations
        
        if passes:
            reason = "Story appears independent with no explicit dependencies mentioned"
        else:
            reason = "Story may have dependencies on other work items"
        
        return {
            "passes": passes,
            "reason": reason,
            "confidence": 0.7
        }
    
    def _check_negotiable(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Check if story is negotiable."""
        description = item.get("description", "")
        ac = item.get("acceptance_criteria", "")
        
        # Look for flexibility indicators
        flexible_words = ["could", "should", "might", "consider", "option", "alternative"]
        rigid_words = ["must", "shall", "required", "mandatory", "exactly"]
        
        text = (description + " " + ac).lower()
        has_flexibility = any(word in text for word in flexible_words)
        is_rigid = sum(1 for word in rigid_words if word in text) > 3
        
        passes = has_flexibility or not is_rigid
        
        if passes:
            reason = "Story allows for negotiation and flexibility in implementation"
        else:
            reason = "Story appears overly prescriptive with limited negotiation room"
        
        return {
            "passes": passes,
            "reason": reason,
            "confidence": 0.6
        }
    
    def _check_valuable(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Check if story delivers value."""
        business_value = item.get("business_value", "")
        description = item.get("description", "")
        
        # Check for value indicators
        value_words = ["user", "customer", "benefit", "value", "improve", "enable", "allow"]
        text = (business_value + " " + description).lower()
        
        has_value_statement = bool(business_value.strip())
        mentions_value = any(word in text for word in value_words)
        
        passes = has_value_statement or mentions_value
        
        if passes:
            reason = "Story clearly articulates value to users or stakeholders"
        else:
            reason = "Business value is not clearly stated"
        
        return {
            "passes": passes,
            "reason": reason,
            "confidence": 0.8
        }
    
    def _check_estimable(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Check if story is estimable."""
        description = item.get("description", "")
        ac = item.get("acceptance_criteria", "")
        
        # Check for clarity and detail
        has_description = len(description.split()) > 10
        has_ac = bool(ac.strip())
        has_enough_detail = len((description + ac).split()) > 30
        
        # Look for uncertainty indicators
        uncertain_words = ["unclear", "unknown", "tbd", "to be determined", "not sure"]
        text = (description + " " + ac).lower()
        has_uncertainty = any(word in text for word in uncertain_words)
        
        passes = has_description and has_ac and has_enough_detail and not has_uncertainty
        
        if passes:
            reason = "Story has sufficient detail for estimation"
        else:
            reason = "Story lacks detail or has too much uncertainty for reliable estimation"
        
        return {
            "passes": passes,
            "reason": reason,
            "confidence": 0.75
        }
    
    def _check_small(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Check if story is appropriately sized."""
        description = item.get("description", "")
        ac = item.get("acceptance_criteria", "")
        
        # Heuristics for size
        total_words = len((description + ac).split())
        
        # Look for scope indicators
        large_scope_words = ["multiple", "all", "entire", "complete", "full", "comprehensive"]
        text = (description + ac).lower()
        has_large_scope = sum(1 for word in large_scope_words if word in text) > 2
        
        # Count acceptance criteria items (rough proxy)
        ac_items = len([line for line in ac.split('\n') if line.strip()])
        
        # Story is small if it's focused and not too many criteria
        passes = total_words < 200 and ac_items < 10 and not has_large_scope
        
        if passes:
            reason = "Story is appropriately sized for a single iteration"
        else:
            reason = "Story may be too large and should be split into smaller stories"
        
        return {
            "passes": passes,
            "reason": reason,
            "confidence": 0.65
        }
    
    def _check_testable(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Check if story is testable."""
        ac = item.get("acceptance_criteria", "")
        
        # Check for testability indicators
        has_ac = bool(ac.strip())
        
        test_words = ["verify", "test", "check", "validate", "confirm", "demonstrate"]
        observable_words = ["display", "show", "return", "save", "update", "create", "delete", "send"]
        
        ac_lower = ac.lower()
        has_test_language = any(word in ac_lower for word in test_words)
        has_observable = any(word in ac_lower for word in observable_words)
        
        # Numbered criteria are often more testable
        has_structure = any(char.isdigit() for char in ac[:100])
        
        passes = has_ac and (has_test_language or has_observable or has_structure)
        
        if passes:
            reason = "Story has clear, testable acceptance criteria"
        else:
            reason = "Acceptance criteria are missing or not clearly testable"
        
        return {
            "passes": passes,
            "reason": reason,
            "confidence": 0.8
        }
