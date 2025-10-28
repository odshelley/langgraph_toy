"""
Agent state management for the agentic LangGraph framework.
"""

from typing import Any, Dict, List, Optional, TypedDict
from dataclasses import dataclass, field
from datetime import datetime


class AgentState(TypedDict):
    """Main state structure for agents in the LangGraph framework."""
    # Core execution state
    messages: List[Dict[str, Any]]
    current_step: str
    step_count: int
    
    # Agent context
    agent_id: str
    session_id: str
    user_id: Optional[str]
    
    # Tool and action state
    available_tools: List[str]
    tool_results: Dict[str, Any]
    pending_actions: List[Dict[str, Any]]
    
    # Memory and context
    short_term_memory: List[Dict[str, Any]]
    long_term_memory: Dict[str, Any]
    context: Dict[str, Any]
    
    # Execution metadata
    start_time: datetime
    last_updated: datetime
    error_count: int
    max_steps: int
    
    # Custom data
    custom_data: Dict[str, Any]
    question: Optional[str]
    additional_context: Optional[str]  # User-provided context for re-analysis


@dataclass
class ExecutionContext:
    """Additional execution context that supplements the main AgentState."""
    
    agent_id: str
    session_id: str
    max_steps: int = 100
    timeout_seconds: int = 300
    debug_mode: bool = False
    custom_config: Dict[str, Any] = field(default_factory=dict)
    
    def create_initial_state(
        self, 
        user_id: Optional[str] = None,
        initial_message: Optional[str] = None
    ) -> AgentState:
        """Create a new initial agent state."""
        now = datetime.now()
        
        messages = []
        if initial_message:
            messages.append({
                "type": "user", 
                "content": initial_message,
                "timestamp": now.isoformat()
            })
        
        return AgentState(
            messages=messages,
            current_step="start",
            step_count=0,
            agent_id=self.agent_id,
            session_id=self.session_id,
            user_id=user_id,
            available_tools=[],
            tool_results={},
            pending_actions=[],
            short_term_memory=[],
            long_term_memory={},
            context={},
            start_time=now,
            last_updated=now,
            error_count=0,
            max_steps=self.max_steps,
            custom_data={},
            question=None
        )
