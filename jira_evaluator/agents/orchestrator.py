"""
Agent Orchestrator for coordinating multi-agent evaluation workflows.
"""

from typing import Any, Dict, List, Optional
import time
from jira_evaluator.agents.agent_base import (
    Agent,
    AgentContext,
    AgentResponse,
    AgentRole,
    AgentCapability
)
from jira_evaluator.agents.business_context_agent import BusinessContextAgent
from jira_evaluator.agents.acceptance_criteria_agent import AcceptanceCriteriaAgent
from jira_evaluator.agents.invest_validator_agent import INVESTValidatorAgent
from jira_evaluator.agents.recommendation_agent import RecommendationAgent
from jira_evaluator.agents.quality_scorer_agent import QualityScorerAgent
from jira_evaluator.core.memory import ShortTermMemory, LongTermMemory


class AgentOrchestrator:
    """Orchestrates multiple agents to complete evaluation tasks."""
    
    def __init__(
        self,
        llm_provider: Any = None,
        enable_memory: bool = True,
        enable_reflection: bool = False,
        verbose: bool = False
    ):
        """
        Initialize the orchestrator.
        
        Args:
            llm_provider: LLM provider for agents
            enable_memory: Whether to enable memory systems
            enable_reflection: Whether to enable agent reflection
            verbose: Whether to output detailed logs
        """
        self.llm_provider = llm_provider
        self.enable_memory = enable_memory
        self.enable_reflection = enable_reflection
        self.verbose = verbose
        
        # Initialize agents
        self.agents: Dict[str, Agent] = {}
        self._initialize_agents()
        
        # Initialize memory systems
        if enable_memory:
            self.short_term_memory = ShortTermMemory(capacity=100)
            self.long_term_memory = LongTermMemory()
        else:
            self.short_term_memory = None
            self.long_term_memory = None
        
        # Execution history
        self.execution_history: List[Dict[str, Any]] = []
    
    def _initialize_agents(self):
        """Initialize all specialized agents."""
        self.agents = {
            "business_context": BusinessContextAgent(self.llm_provider),
            "acceptance_criteria": AcceptanceCriteriaAgent(self.llm_provider),
            "invest_validator": INVESTValidatorAgent(self.llm_provider),
            "recommendation": RecommendationAgent(self.llm_provider),
            "quality_scorer": QualityScorerAgent(self.llm_provider)
        }
    
    def evaluate(
        self,
        backlog_item: Dict[str, Any],
        selected_agents: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Orchestrate agents to evaluate a backlog item.
        
        Args:
            backlog_item: Backlog item to evaluate
            selected_agents: Optional list of specific agents to use
            
        Returns:
            Comprehensive evaluation results
        """
        start_time = time.time()
        
        # Create agent context
        context = AgentContext(backlog_item=backlog_item)
        
        # Determine which agents to use
        agents_to_run = selected_agents or list(self.agents.keys())
        
        # Define execution workflow
        workflow = self._plan_workflow(agents_to_run)
        
        if self.verbose:
            print(f"Executing workflow with {len(workflow)} steps...")
        
        # Execute workflow
        results = {}
        for step in workflow:
            agent_name = step["agent"]
            task = step["task"]
            
            if agent_name not in self.agents:
                continue
            
            agent = self.agents[agent_name]
            
            if self.verbose:
                print(f"  Running {agent_name}...")
            
            # Execute agent
            response = agent.execute(task, context)
            results[agent_name] = response
            
            # Store result in context for other agents
            context.set_state(f"{agent_name}_result", response.to_dict())
            
            # Store in memory
            if self.short_term_memory:
                self.short_term_memory.add(
                    id=f"{agent_name}_{int(time.time())}",
                    content=response.to_dict(),
                    importance=response.confidence
                )
            
            # Reflection (if enabled)
            if self.enable_reflection:
                reflection = agent.reflect(response, context)
                results[f"{agent_name}_reflection"] = reflection
        
        # Compile final results
        final_results = self._compile_results(results, context)
        
        # Record execution
        execution_time = (time.time() - start_time) * 1000
        execution_record = {
            "timestamp": time.time(),
            "backlog_item": backlog_item,
            "results": final_results,
            "execution_time_ms": execution_time,
            "agents_used": agents_to_run
        }
        self.execution_history.append(execution_record)
        
        # Learn from execution (if long-term memory enabled)
        if self.long_term_memory:
            self._learn_from_execution(execution_record)
        
        if self.verbose:
            print(f"Evaluation complete in {execution_time:.2f}ms")
        
        return final_results
    
    def _plan_workflow(self, agents: List[str]) -> List[Dict[str, str]]:
        """
        Plan the execution workflow.
        
        Args:
            agents: List of agent names to include
            
        Returns:
            Ordered list of workflow steps
        """
        # Define execution order and dependencies
        workflow_order = [
            "business_context",
            "acceptance_criteria",
            "invest_validator",
            "recommendation",  # Depends on previous three
            "quality_scorer"   # Depends on all previous
        ]
        
        # Filter to selected agents and maintain order
        ordered_agents = [a for a in workflow_order if a in agents]
        
        # Build workflow steps
        workflow = []
        for agent_name in ordered_agents:
            if agent_name == "business_context":
                task = "Analyze business background and value"
            elif agent_name == "acceptance_criteria":
                task = "Evaluate acceptance criteria quality"
            elif agent_name == "invest_validator":
                task = "Validate INVEST principles"
            elif agent_name == "recommendation":
                task = "Generate actionable recommendations"
            elif agent_name == "quality_scorer":
                task = "Calculate overall quality scores"
            else:
                task = f"Execute {agent_name}"
            
            workflow.append({
                "agent": agent_name,
                "task": task
            })
        
        return workflow
    
    def _compile_results(
        self,
        agent_results: Dict[str, AgentResponse],
        context: AgentContext
    ) -> Dict[str, Any]:
        """
        Compile results from all agents into final output.
        
        Args:
            agent_results: Results from each agent
            context: Agent context
            
        Returns:
            Compiled results
        """
        compiled = {
            "backlog_item": context.backlog_item,
            "agent_results": {},
            "summary": {},
            "metadata": {
                "agents_executed": list(agent_results.keys()),
                "total_execution_time_ms": sum(
                    r.execution_time_ms for r in agent_results.values()
                )
            }
        }
        
        # Extract key results from each agent
        for agent_name, response in agent_results.items():
            compiled["agent_results"][agent_name] = response.to_dict()
            
            # Extract summary information
            if agent_name == "business_context":
                result = response.result
                compiled["summary"]["has_business_background"] = result.get("has_business_background", False)
                compiled["summary"]["has_business_value"] = result.get("has_business_value", False)
                compiled["summary"]["business_background_quality"] = result.get("business_background_quality")
                compiled["summary"]["business_value_quality"] = result.get("business_value_quality")
            
            elif agent_name == "acceptance_criteria":
                result = response.result
                compiled["summary"]["has_acceptance_criteria"] = result.get("has_acceptance_criteria", False)
                compiled["summary"]["acceptance_criteria_quality"] = result.get("acceptance_criteria_quality")
            
            elif agent_name == "invest_validator":
                result = response.result
                compiled["summary"]["invest_evaluation"] = result.get("invest_evaluation")
            
            elif agent_name == "recommendation":
                result = response.result
                compiled["summary"]["recommendations"] = result.get("recommendations", [])
            
            elif agent_name == "quality_scorer":
                result = response.result
                compiled["summary"]["overall_score"] = result.get("overall_score", 0.0)
                compiled["summary"]["component_scores"] = result.get("component_scores", {})
                compiled["summary"]["grade"] = result.get("grade")
                compiled["summary"]["quality_level"] = result.get("quality_level")
        
        return compiled
    
    def _learn_from_execution(self, execution_record: Dict[str, Any]):
        """
        Learn from execution and update long-term memory.
        
        Args:
            execution_record: Record of the execution
        """
        if not self.long_term_memory:
            return
        
        results = execution_record.get("results", {})
        summary = results.get("summary", {})
        
        # Record patterns
        if summary.get("overall_score", 0) > 0.8:
            self.long_term_memory.add_pattern({
                "category": "high_quality",
                "characteristics": {
                    "has_business_background": summary.get("has_business_background"),
                    "has_business_value": summary.get("has_business_value"),
                    "has_acceptance_criteria": summary.get("has_acceptance_criteria")
                }
            })
        
        # Record common issues
        recommendations = summary.get("recommendations", [])
        for rec in recommendations[:3]:  # Top 3 recommendations
            self.long_term_memory.add_common_issue({
                "issue": rec,
                "frequency": 1
            })
    
    def get_agent(self, agent_name: str) -> Optional[Agent]:
        """
        Get an agent by name.
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Agent instance or None
        """
        return self.agents.get(agent_name)
    
    def list_agents(self) -> List[str]:
        """
        List all available agents.
        
        Returns:
            List of agent names
        """
        return list(self.agents.keys())
    
    def get_execution_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent execution history.
        
        Args:
            limit: Maximum number of records
            
        Returns:
            List of execution records
        """
        return self.execution_history[-limit:]
