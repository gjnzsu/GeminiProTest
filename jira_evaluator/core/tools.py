"""
Tool system for agent capabilities.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass


@dataclass
class ToolParameter:
    """Parameter definition for a tool."""
    
    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None


class Tool(ABC):
    """Abstract base class for agent tools."""
    
    def __init__(self, name: str, description: str):
        """
        Initialize a tool.
        
        Args:
            name: Tool name
            description: Tool description
        """
        self.name = name
        self.description = description
    
    @abstractmethod
    def get_parameters(self) -> List[ToolParameter]:
        """
        Get the parameters this tool accepts.
        
        Returns:
            List of tool parameters
        """
        pass
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """
        Execute the tool.
        
        Args:
            **kwargs: Tool parameters
            
        Returns:
            Tool execution result
        """
        pass
    
    def validate_parameters(self, params: Dict[str, Any]) -> bool:
        """
        Validate parameters before execution.
        
        Args:
            params: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        tool_params = {p.name: p for p in self.get_parameters()}
        
        # Check required parameters
        for param in self.get_parameters():
            if param.required and param.name not in params:
                return False
        
        return True
    
    def __repr__(self) -> str:
        return f"Tool(name={self.name})"


class ValidationTool(Tool):
    """Tool for validating data against schemas and rules."""
    
    def __init__(self):
        super().__init__(
            name="validate",
            description="Validate data against schemas and business rules"
        )
    
    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="data",
                type="dict",
                description="Data to validate"
            ),
            ToolParameter(
                name="schema",
                type="str",
                description="Validation schema name",
                required=False
            )
        ]
    
    def execute(self, **kwargs) -> Any:
        """Execute validation."""
        data = kwargs.get("data", {})
        schema = kwargs.get("schema", "default")
        
        # Basic validation logic
        results = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Check for required fields based on schema
        if schema == "backlog_item":
            required_fields = ["title", "description"]
            for field in required_fields:
                if not data.get(field):
                    results["valid"] = False
                    results["errors"].append(f"Missing required field: {field}")
        
        return results


class TextAnalysisTool(Tool):
    """Tool for analyzing text quality and completeness."""
    
    def __init__(self):
        super().__init__(
            name="analyze_text",
            description="Analyze text for quality, completeness, and clarity"
        )
    
    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="text",
                type="str",
                description="Text to analyze"
            ),
            ToolParameter(
                name="criteria",
                type="list",
                description="Analysis criteria",
                required=False,
                default=["length", "clarity", "completeness"]
            )
        ]
    
    def execute(self, **kwargs) -> Any:
        """Execute text analysis."""
        text = kwargs.get("text", "")
        criteria = kwargs.get("criteria", ["length", "clarity", "completeness"])
        
        results = {
            "word_count": len(text.split()),
            "char_count": len(text),
            "has_content": bool(text.strip()),
            "scores": {}
        }
        
        # Simple scoring
        if "length" in criteria:
            word_count = results["word_count"]
            if word_count < 10:
                results["scores"]["length"] = 0.3
            elif word_count < 50:
                results["scores"]["length"] = 0.7
            else:
                results["scores"]["length"] = 1.0
        
        if "clarity" in criteria:
            # Simple heuristic: presence of punctuation and structure
            has_punctuation = any(p in text for p in ['.', '!', '?'])
            results["scores"]["clarity"] = 0.8 if has_punctuation else 0.5
        
        if "completeness" in criteria:
            # Check for common completeness indicators
            indicators = ["what", "why", "how", "when", "who"]
            found = sum(1 for ind in indicators if ind.lower() in text.lower())
            results["scores"]["completeness"] = min(1.0, found / 3)
        
        return results


class ToolRegistry:
    """Registry for managing available tools."""
    
    def __init__(self):
        """Initialize the tool registry."""
        self._tools: Dict[str, Tool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register default tools."""
        self.register(ValidationTool())
        self.register(TextAnalysisTool())
    
    def register(self, tool: Tool):
        """
        Register a tool.
        
        Args:
            tool: Tool to register
        """
        self._tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """
        Get a tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            Tool instance or None
        """
        return self._tools.get(name)
    
    def list_tools(self) -> List[str]:
        """
        List all available tools.
        
        Returns:
            List of tool names
        """
        return list(self._tools.keys())
    
    def get_tools_for_agent(self, agent_capabilities: List[str]) -> List[Tool]:
        """
        Get tools suitable for an agent's capabilities.
        
        Args:
            agent_capabilities: List of agent capabilities
            
        Returns:
            List of suitable tools
        """
        # For now, return all tools
        # In a more sophisticated implementation, filter by capability
        return list(self._tools.values())
