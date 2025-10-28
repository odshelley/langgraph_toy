# Agentic LangGraph Workflow Architecture

## Overview

The agentic LangGraph workflow is a sophisticated human-in-the-loop system that analyzes user questions through multiple stages, with the ability to pause for user input and incorporate additional context for re-analysis.

## System Architecture

### 3-Tier Architecture

```
┌─────────────────┐    HTTP/REST     ┌──────────────┐    Invoke/Resume    ┌─────────────────┐
│   Streamlit     │ ◄──────────────► │   FastAPI    │ ◄─────────────────► │   LangGraph     │
│   Frontend      │                  │   Backend    │                     │   Workflow      │
└─────────────────┘                  └──────────────┘                     └─────────────────┘
       ▲                                     ▲                                      ▲
       │                                     │                                      │
   User Input                          Session Mgmt                          State Mgmt
   Decision UI                         Thread IDs                           Checkpointing
```

## Workflow Flow Diagram

```mermaid
graph TD
    A[Start] --> B[Process Question]
    B --> C[Analysis Node]
    C --> D{Interrupt: User Decision}
    D -->|Continue| E[Final Response]
    D -->|Provide Context| F[Re-Analysis]
    D -->|Stop| G[End]
    F --> E
    E --> H[Completed]
    
    style D fill:#ff9999
    style C fill:#99ccff
    style F fill:#99ff99
```

## Core Components

### 1. Node Functions

#### `process_question_node()`
- **Purpose**: Initial question analysis and categorization
- **Input**: User question from state
- **Output**: Question analysis and categorization
- **LLM Role**: Question understanding and complexity assessment

#### `analysis_node()`
- **Purpose**: Strategic analysis with interrupt for user decision
- **Key Features**:
  - Performs detailed strategic breakdown
  - **Critical**: Calls `interrupt()` for user input
  - Processes resume payload when workflow continues
- **Output**: Analysis + user decision + additional context

#### `re_analysis_node()`
- **Purpose**: Incorporates user-provided additional context
- **Input**: Original question + previous analysis + new context
- **Output**: Updated analysis incorporating new information
- **Triggers**: When user provides additional context

#### `final_response_node()`
- **Purpose**: Generates comprehensive final answer
- **Input**: All previous analysis and context
- **Output**: Final formatted response to user

### 2. Routing Logic

#### `user_decision_router()`
Smart routing function that determines workflow path:

```python
# Smart routing logic
if additional_context and additional_context.strip():
    return "re_analysis"  # Has context → re-analyze
elif user_decision == "provide_context":
    return "re_analysis"  # Wants to provide context
elif user_decision == "stop":
    return "__end__"      # Stop workflow
else:
    return "final_response"  # Continue normally
```

## LangGraph Interrupt System

### How Interrupts Work

1. **Interrupt Call**: `interrupt("message")` pauses execution
2. **State Persistence**: LangGraph saves state using checkpointer
3. **Return to Caller**: Result contains `__interrupt__` key
4. **Resume**: Use `Command(resume=payload)` to continue
5. **Payload Processing**: Resume payload becomes return value of `interrupt()`

### Critical Rules

- ✅ **NEVER** wrap `interrupt()` in try/catch blocks
- ✅ Keep interrupt calls consistent across executions
- ✅ Use JSON-serializable payloads only
- ✅ Side effects before interrupt must be idempotent

## State Management

### AgentState Structure

```python
class AgentState(TypedDict):
    # Core execution
    messages: List[Dict[str, Any]]
    current_step: str
    
    # User interaction
    question: Optional[str]
    user_decision: Optional[str]        # "continue", "provide_context", "stop"
    additional_context: Optional[str]   # User-provided context
    
    # ... other fields
```

### State Flow

1. **Initial State**: Created with user question
2. **Analysis State**: Updated with strategic analysis
3. **Interrupt State**: Contains `__interrupt__` key when paused
4. **Resume State**: Incorporates user decision and context
5. **Final State**: Contains complete conversation history

## API Integration

### Session Management

```python
# Each session has:
{
    "thread_id": {"configurable": {"thread_id": session_id}},
    "state": current_agent_state,
    "status": "interrupted" | "completed",
    "created_at": datetime
}
```

### Interrupt Detection

```python
# API checks for interrupts
is_interrupted = "__interrupt__" in result
status = "interrupted" if is_interrupted else "completed"
```

### Resume Pattern

```python
# Resume with user input
resume_payload = {
    "decision": request.decision,
    "additional_context": request.additional_context
}
result = workflow.invoke(Command(resume=resume_payload), config=thread_id)
```

## User Experience Flow

### 1. Question Submission
- User enters question in Streamlit UI
- API creates new session and starts workflow
- Workflow processes and analyzes question

### 2. Decision Point
- Analysis completes and triggers interrupt
- UI shows three options:
  - **Continue**: Proceed to final answer
  - **Provide Context**: Add more information
  - **Stop**: End the workflow

### 3. Context Provision (Optional)
- If user selects "Provide Context"
- UI shows text area for additional information
- Context is sent to API for re-analysis

### 4. Final Response
- Workflow generates comprehensive answer
- All context and analysis inform the response
- Session marked as completed

## Key Features

### Human-in-the-Loop
- **Pause Points**: Strategic interrupt after analysis
- **User Control**: Three clear decision options
- **Context Integration**: Seamless incorporation of user input

### Adaptive Routing
- **Smart Logic**: Routes based on context presence
- **Fallback Handling**: Graceful handling of edge cases
- **State Persistence**: Maintains context across interrupts

### Error Handling
- **LLM Errors**: Graceful error messages
- **State Validation**: Checks for required fields
- **Recovery**: Can resume from error states

## Technical Implementation

### Dependencies
- **LangGraph**: Core workflow engine
- **LangChain**: LLM integration and message handling
- **FastAPI**: REST API backend
- **Streamlit**: Interactive frontend

### Persistence
- **MemorySaver**: In-memory checkpointing (development)
- **Thread IDs**: Session-based state management
- **State Serialization**: JSON-compatible state structure

### LLM Integration
- **Multi-provider**: Supports OpenAI with fallback options
- **Structured Prompts**: Consistent system/human message patterns
- **Error Resilience**: Handles LLM failures gracefully

## Configuration

### Workflow Compilation
```python
workflow.compile(checkpointer=MemorySaver())
```

### Node Registration
```python
workflow.add_node("analysis", analysis_node)
workflow.add_conditional_edges("analysis", user_decision_router, {...})
```

### Entry Point
```python
workflow.set_entry_point("process_question")
```

This architecture provides a robust, scalable foundation for building sophisticated human-in-the-loop AI applications with LangGraph.