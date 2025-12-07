"""
Configuration for the agent framework.
"""

from typing import Dict, List, Any
from dataclasses import dataclass, field


@dataclass
class AgentConfig:
    """Configuration for individual agents."""
    
    enabled: bool = True
    temperature: float = 0.7
    max_retries: int = 3
    timeout_seconds: float = 30.0
    custom_params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OrchestratorConfig:
    """Configuration for the orchestrator."""
    
    # Memory settings
    enable_short_term_memory: bool = True
    enable_long_term_memory: bool = False
    short_term_capacity: int = 100
    long_term_storage_path: str = ""
    
    # Execution settings
    enable_reflection: bool = False
    enable_parallel_execution: bool = False
    verbose: bool = False
    
    # Agent selection
    default_agents: List[str] = field(default_factory=lambda: [
        "business_context",
        "acceptance_criteria",
        "invest_validator",
        "recommendation",
        "quality_scorer"
    ])
    
    # Scoring weights
    scoring_weights: Dict[str, float] = field(default_factory=lambda: {
        "business_context": 0.25,
        "acceptance_criteria": 0.30,
        "invest_compliance": 0.45
    })
    
    # Agent-specific configs
    agent_configs: Dict[str, AgentConfig] = field(default_factory=dict)
    
    def get_agent_config(self, agent_name: str) -> AgentConfig:
        """Get configuration for a specific agent."""
        return self.agent_configs.get(agent_name, AgentConfig())


# Default configuration
DEFAULT_CONFIG = OrchestratorConfig()


# Verbose configuration (for debugging)
VERBOSE_CONFIG = OrchestratorConfig(
    enable_short_term_memory=True,
    enable_long_term_memory=True,
    enable_reflection=True,
    verbose=True
)


# Minimal configuration (fastest execution)
MINIMAL_CONFIG = OrchestratorConfig(
    enable_short_term_memory=False,
    enable_long_term_memory=False,
    enable_reflection=False,
    verbose=False,
    default_agents=["business_context", "acceptance_criteria", "quality_scorer"]
)
