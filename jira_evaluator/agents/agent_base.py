"""
Base classes for the agentic framework.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
import uuid


class AgentCapability(Enum):
    """Capabilities that agents can have."""
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    RECOMMEND = "recommend"
    VALIDATE = "validate"
    SCORE = "score"
    REASON = "reason"
    REFLECT = "reflect"
    COLLABORATE = "collaborate"


class AgentRole(Enum):
    """Roles that agents can play."""
    BUSINESS_ANALYST = "business_analyst"
    QUALITY_ASSESSOR = "quality_assessor"
    TECHNICAL_VALIDATOR = "technical_validator"
    RECOMMENDATION_SPECIALIST = "recommendation_specialist"
    ORCHESTRATOR = "orchestrator"


@dataclass
class AgentMessage:
    """Message for inter-agent communication."""
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    receiver: Optional[str] = None  # None means broadcast
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    message_type: str = "info"  # info, request, response, error
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            "id": self.id,
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "message_type": self.message_type
        }


@dataclass
class AgentContext:
    """Shared context across agents."""
    
    backlog_item: Dict[str, Any] = field(default_factory=dict)
    messages: List[AgentMessage] = field(default_factory=list)
    shared_state: Dict[str, Any] = field(default_factory=dict)
    evaluation_history: List[Dict[str, Any]] = field(default_factory=list)
    
    def add_message(self, message: AgentMessage):
        """Add a message to the context."""
        self.messages.append(message)
    
    def get_messages_for(self, agent_name: str) -> List[AgentMessage]:
        """Get messages for a specific agent."""
        return [
            msg for msg in self.messages
            if msg.receiver == agent_name or msg.receiver is None
        ]
    
    def set_state(self, key: str, value: Any):
        """Set a value in shared state."""
        self.shared_state[key] = value
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get a value from shared state."""
        return self.shared_state.get(key, default)


@dataclass
class ThoughtStep:
    """A single step in chain-of-thought reasoning."""
    
    step_number: int
    thought: str
    reasoning: str
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentResponse:
    """Response from an agent."""
    
    agent_name: str
    result: Any
    reasoning_trace: List[ThoughtStep] = field(default_factory=list)
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    execution_time_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert response to dictionary."""
        return {
            "agent_name": self.agent_name,
            "result": self.result,
            "reasoning_trace": [
                {
                    "step": step.step_number,
                    "thought": step.thought,
                    "reasoning": step.reasoning,
                    "confidence": step.confidence
                }
                for step in self.reasoning_trace
            ],
            "confidence": self.confidence,
            "metadata": self.metadata,
            "execution_time_ms": self.execution_time_ms
        }


class Agent(ABC):
    """Abstract base class for all agents."""
    
    def __init__(
        self,
        name: str,
        role: AgentRole,
        capabilities: List[AgentCapability],
        llm_provider: Optional[Any] = None
    ):
        """
        Initialize an agent.
        
        Args:
            name: Unique name for the agent
            role: Role the agent plays
            capabilities: List of capabilities the agent has
            llm_provider: LLM provider for generation
        """
        self.name = name
        self.role = role
        self.capabilities = capabilities
        self.llm_provider = llm_provider
        self.tools: List[Any] = []
        self.memory: Dict[str, Any] = {}
    
    @abstractmethod
    def execute(
        self,
        task: str,
        context: AgentContext,
        **kwargs
    ) -> AgentResponse:
        """
        Execute the agent's task.
        
        Args:
            task: Description of the task to perform
            context: Shared context with other agents
            **kwargs: Additional parameters
            
        Returns:
            AgentResponse with results and reasoning
        """
        pass
    
    def plan(self, task: str, context: AgentContext) -> List[str]:
        """
        Plan the steps to complete a task.
        
        Args:
            task: Task description
            context: Agent context
            
        Returns:
            List of planned steps
        """
        # Default implementation - can be overridden
        return [f"Execute task: {task}"]
    
    def reflect(self, response: AgentResponse, context: AgentContext) -> Dict[str, Any]:
        """
        Reflect on the agent's own response.
        
        Args:
            response: The agent's response
            context: Agent context
            
        Returns:
            Reflection results with potential improvements
        """
        # Default implementation - can be overridden
        return {
            "confidence": response.confidence,
            "improvements": [],
            "self_critique": "No reflection performed"
        }
    
    def add_tool(self, tool: Any):
        """Add a tool to the agent's toolkit."""
        self.tools.append(tool)
    
    def has_capability(self, capability: AgentCapability) -> bool:
        """Check if agent has a specific capability."""
        return capability in self.capabilities
    
    def send_message(
        self,
        content: str,
        receiver: Optional[str],
        context: AgentContext,
        message_type: str = "info",
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Send a message to another agent or broadcast.
        
        Args:
            content: Message content
            receiver: Receiver agent name (None for broadcast)
            context: Agent context
            message_type: Type of message
            metadata: Additional metadata
        """
        message = AgentMessage(
            sender=self.name,
            receiver=receiver,
            content=content,
            message_type=message_type,
            metadata=metadata or {}
        )
        context.add_message(message)
    
    def _generate_with_llm(
        self,
        prompt: str,
        temperature: Optional[float] = None
    ) -> str:
        """
        Generate text using the LLM provider.
        
        Args:
            prompt: Input prompt
            temperature: Optional temperature override
            
        Returns:
            Generated text
        """
        if not self.llm_provider:
            raise ValueError(f"Agent {self.name} has no LLM provider configured")
        
        return self.llm_provider.generate(prompt, temperature=temperature)
    
    def __repr__(self) -> str:
        return f"Agent(name={self.name}, role={self.role.value}, capabilities={[c.value for c in self.capabilities]})"
