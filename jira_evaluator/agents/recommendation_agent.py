"""
Recommendation Generator Agent.
"""

from typing import Any, Dict, List
import time
from jira_evaluator.agents.agent_base import (
    Agent,
    AgentRole,
    AgentCapability,
    AgentContext,
    AgentResponse,
    ThoughtStep
)


class RecommendationAgent(Agent):
    """Agent specialized in generating actionable recommendations."""
    
    def __init__(self, llm_provider: Any = None):
        """
        Initialize the Recommendation Agent.
        
        Args:
            llm_provider: LLM provider for generation
        """
        super().__init__(
            name="RecommendationAgent",
            role=AgentRole.RECOMMENDATION_SPECIALIST,
            capabilities=[
                AgentCapability.RECOMMEND,
                AgentCapability.ANALYZE,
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
        Execute recommendation generation.
        
        Args:
            task: Task description
            context: Shared agent context
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with recommendations
        """
        start_time = time.time()
        
        # Gather insights from other agents
        business_context = context.get_state("business_context_result", {})
        ac_evaluation = context.get_state("ac_evaluation_result", {})
        invest_validation = context.get_state("invest_validation_result", {})
        
        # Generate recommendations based on findings
        recommendations = []
        priorities = []
        
        # Business context recommendations
        bc_recs = self._generate_business_recommendations(business_context)
        recommendations.extend(bc_recs)
        priorities.extend([("high" if "missing" in r.lower() else "medium") for r in bc_recs])
        
        # Acceptance criteria recommendations
        ac_recs = self._generate_ac_recommendations(ac_evaluation)
        recommendations.extend(ac_recs)
        priorities.extend([("high" if "missing" in r.lower() else "medium") for r in ac_recs])
        
        # INVEST recommendations
        invest_recs = self._generate_invest_recommendations(invest_validation)
        recommendations.extend(invest_recs)
        priorities.extend([("medium" if len(invest_recs) > 0 else "low") for _ in invest_recs])
        
        # Build reasoning trace
        thought_steps = [
            ThoughtStep(
                step_number=1,
                thought="Analyzing findings from all evaluation agents",
                reasoning=f"Collected {len(business_context)} business insights, {len(ac_evaluation)} AC insights, {len(invest_validation)} INVEST insights",
                confidence=0.9
            ),
            ThoughtStep(
                step_number=2,
                thought="Prioritizing issues by impact and urgency",
                reasoning=f"Generated {len(recommendations)} recommendations across all areas",
                confidence=0.85
            ),
            ThoughtStep(
                step_number=3,
                thought="Formulating actionable improvement suggestions",
                reasoning="Ensuring recommendations are specific, actionable, and prioritized",
                confidence=0.8
            )
        ]
        
        # Prioritize and deduplicate
        prioritized_recs = self._prioritize_recommendations(
            recommendations,
            priorities
        )
        
        # Build result
        result = {
            "recommendations": prioritized_recs,
            "total_count": len(prioritized_recs),
            "by_priority": {
                "high": [r for r, p in zip(prioritized_recs, priorities) if p == "high"],
                "medium": [r for r, p in zip(prioritized_recs, priorities) if p == "medium"],
                "low": [r for r, p in zip(prioritized_recs, priorities) if p == "low"]
            }
        }
        
        execution_time = (time.time() - start_time) * 1000
        
        return AgentResponse(
            agent_name=self.name,
            result=result,
            reasoning_trace=thought_steps,
            confidence=0.85,
            metadata={
                "sources": ["business_context", "acceptance_criteria", "invest_validation"],
                "recommendation_count": len(prioritized_recs)
            },
            execution_time_ms=execution_time
        )
    
    def _generate_business_recommendations(
        self,
        business_context: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations for business context."""
        recommendations = []
        
        if not business_context:
            return recommendations
        
        result = business_context.get("result", {})
        issues = result.get("issues", [])
        
        if not result.get("has_business_background"):
            recommendations.append(
                "Add business background explaining the context, problem, and current situation"
            )
        elif "too brief" in str(issues).lower():
            recommendations.append(
                "Expand business background to include: current state, problem statement, and affected stakeholders"
            )
        
        if not result.get("has_business_value"):
            recommendations.append(
                "Add business value statement with quantifiable benefits and expected outcomes"
            )
        elif "too brief" in str(issues).lower():
            recommendations.append(
                "Enhance business value with specific metrics, ROI, or user impact measurements"
            )
        
        return recommendations
    
    def _generate_ac_recommendations(
        self,
        ac_evaluation: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations for acceptance criteria."""
        recommendations = []
        
        if not ac_evaluation:
            return recommendations
        
        result = ac_evaluation.get("result", {})
        issues = result.get("issues", [])
        
        if not result.get("has_acceptance_criteria"):
            recommendations.append(
                "Add acceptance criteria defining clear success conditions for this story"
            )
        else:
            for issue in issues:
                if "specificity" in issue.lower() or "specific" in issue.lower():
                    recommendations.append(
                        "Make acceptance criteria more specific using 'must', 'should', or 'will' statements"
                    )
                elif "measurable" in issue.lower():
                    recommendations.append(
                        "Add measurable outcomes to acceptance criteria (e.g., response time, count, percentage)"
                    )
                elif "test" in issue.lower():
                    recommendations.append(
                        "Ensure each criterion is testable with observable outcomes"
                    )
                elif "number" in issue.lower():
                    recommendations.append(
                        "Number acceptance criteria for better organization and tracking"
                    )
        
        return recommendations
    
    def _generate_invest_recommendations(
        self,
        invest_validation: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations for INVEST principles."""
        recommendations = []
        
        if not invest_validation:
            return recommendations
        
        result = invest_validation.get("result", {})
        failed = result.get("failed_principles", [])
        invest_eval = result.get("invest_evaluation", {})
        
        for principle in failed:
            reason = invest_eval.get(f"{principle}_reason", "")
            
            if principle == "independent":
                recommendations.append(
                    f"Reduce dependencies: {reason}. Consider splitting or reordering work."
                )
            elif principle == "negotiable":
                recommendations.append(
                    f"Allow flexibility: {reason}. Focus on 'what' not 'how'."
                )
            elif principle == "valuable":
                recommendations.append(
                    f"Clarify value: {reason}. Explain user/business benefit."
                )
            elif principle == "estimable":
                recommendations.append(
                    f"Add detail: {reason}. Provide enough information for estimation."
                )
            elif principle == "small":
                recommendations.append(
                    f"Reduce scope: {reason}. Split into smaller, focused stories."
                )
            elif principle == "testable":
                recommendations.append(
                    f"Improve testability: {reason}. Add clear, verifiable criteria."
                )
        
        return recommendations
    
    def _prioritize_recommendations(
        self,
        recommendations: List[str],
        priorities: List[str]
    ) -> List[str]:
        """Prioritize and deduplicate recommendations."""
        # Deduplicate
        seen = set()
        unique_recs = []
        unique_priorities = []
        
        for rec, priority in zip(recommendations, priorities):
            if rec.lower() not in seen:
                seen.add(rec.lower())
                unique_recs.append(rec)
                unique_priorities.append(priority)
        
        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        sorted_pairs = sorted(
            zip(unique_recs, unique_priorities),
            key=lambda x: priority_order.get(x[1], 3)
        )
        
        return [rec for rec, _ in sorted_pairs]
