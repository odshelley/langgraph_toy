"""
Tool registry and base classes for the agentic LangGraph framework.

This module provides a comprehensive system for defining, registering,
and managing tools that agents can use during their execution.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Callable, Type, Union
from dataclasses import dataclass
from pydantic import BaseModel, Field
import json
from datetime import datetime


class ToolOutput(BaseModel):
    """Base class for tool output validation using Pydantic."""
    success: bool = Field(description="Whether the tool execution was successful")
    result: Any = Field(description="The result of the tool execution")
    error: Optional[str] = Field(description="Error message if execution failed", default=None)
    metadata: Dict[str, Any] = Field(description="Additional metadata", default_factory=dict)


class BaseTool(ABC):
    """
    Abstract base class for all agent tools.
    
    Tools are discrete functions that agents can call to perform
    specific actions or retrieve information.
    """
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self._execution_count = 0
    
    @abstractmethod
    def execute(self, **kwargs) -> ToolOutput:
        """Execute the tool with the given arguments."""
        pass
    
    def __call__(self, **kwargs) -> ToolOutput:
        """Make the tool callable."""
        self._execution_count += 1
        return self.execute(**kwargs)


class ToolRegistry:
    """Registry for managing and organizing agent tools."""
    
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
    
    def register(self, tool: BaseTool) -> None:
        """Register a tool in the registry."""
        self._tools[tool.name] = tool
    
    def get(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name."""
        return self._tools.get(name)
    
    def list_tools(self) -> List[str]:
        """List all registered tool names."""
        return list(self._tools.keys())


# Create a global registry instance
global_registry = ToolRegistry()
