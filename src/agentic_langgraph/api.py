"""
FastAPI backend for the agentic LangGraph framework.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uuid
from datetime import datetime
from langgraph.types import Command


from .workflow import default_workflow
from .state import AgentState, ExecutionContext

app = FastAPI(title="Agentic LangGraph API", version="0.1.0")

# In-memory storage for workflow sessions (use Redis/DB in production)
active_sessions: Dict[str, Dict[str, Any]] = {}

class QuestionRequest(BaseModel):
    question: str
    user_id: Optional[str] = None

class ContinueRequest(BaseModel):
    session_id: str
    decision: str = "continue"  # "continue", "provide_context", "stop"
    additional_context: Optional[str] = None

class WorkflowResponse(BaseModel):
    session_id: str
    status: str  # "running", "interrupted", "completed", "error"
    messages: list
    current_step: str
    needs_user_input: bool = False

@app.post("/start_workflow", response_model=WorkflowResponse)
async def start_workflow(request: QuestionRequest):
    """Start a new workflow with a user question."""
    
    # Create unique session
    session_id = str(uuid.uuid4())
    thread_id = {"configurable": {"thread_id": session_id}}
    
    # Create initial state
    context = ExecutionContext(
        agent_id="default_agent",
        session_id=session_id
    )
    
    initial_state = context.create_initial_state(
        user_id=request.user_id,
        initial_message=request.question
    )
    
    # Add question to state for the workflow to process
    initial_state["question"] = request.question
    
    try:
        # Run the workflow - it will stop at the interrupt point
        result = default_workflow.invoke(initial_state, config=thread_id)
        
        # Check if workflow was interrupted
        is_interrupted = "__interrupt__" in result
        
        # Store session info
        active_sessions[session_id] = {
            "thread_id": thread_id,
            "state": result,
            "created_at": datetime.now(),
            "status": "interrupted" if is_interrupted else "completed"
        }
        
        return WorkflowResponse(
            session_id=session_id,
            status=active_sessions[session_id]["status"],
            messages=result.get("messages", []),
            current_step=result.get("current_step", "unknown"),
            needs_user_input=active_sessions[session_id]["status"] == "interrupted"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow error: {str(e)}")

@app.post("/continue_workflow", response_model=WorkflowResponse)
async def continue_workflow(request: ContinueRequest):
    """Continue an interrupted workflow with user decision."""
    
    if request.session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = active_sessions[request.session_id]
    
    if session["status"] != "interrupted":
        raise HTTPException(status_code=400, detail="Workflow is not in interrupted state")
    
    try:
        # Proper LangGraph approach - pass user decision in state
        update_data = {
            "user_decision": request.decision
        }
        
        # If providing additional context, add it to state
        if request.decision == "provide_context" and request.additional_context:
            update_data["additional_context"] = request.additional_context
        
        
        # Create resume payload with user decision
        resume_payload = {
            "decision": request.decision,
            "additional_context": request.additional_context if request.additional_context else ""
        }
        
        # Resume the interrupted workflow
        current_config = session["thread_id"]
        result = default_workflow.invoke(Command(resume=resume_payload), config=current_config)
        
        # Update session
        session["state"] = result
        session["status"] = "completed" if result.get("current_step") == "completed" else "interrupted"
        
        return WorkflowResponse(
            session_id=request.session_id,
            status=session["status"],
            messages=result.get("messages", []),
            current_step=result.get("current_step", "unknown"),
            needs_user_input=session["status"] == "interrupted"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Continue workflow error: {str(e)}")

@app.get("/workflow_status/{session_id}", response_model=WorkflowResponse)
async def get_workflow_status(session_id: str):
    """Get the current status of a workflow."""
    
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = active_sessions[session_id]
    state = session["state"]
    
    return WorkflowResponse(
        session_id=session_id,
        status=session["status"],
        messages=state.get("messages", []),
        current_step=state.get("current_step", "unknown"),
        needs_user_input=session["status"] == "interrupted"
    )

@app.get("/active_sessions")
async def get_active_sessions():
    """Get list of all active sessions."""
    return {
        "sessions": [
            {
                "session_id": sid,
                "status": session["status"],
                "created_at": session["created_at"].isoformat(),
                "current_step": session["state"].get("current_step", "unknown")
            }
            for sid, session in active_sessions.items()
        ]
    }

@app.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a workflow session."""
    if session_id in active_sessions:
        del active_sessions[session_id]
        return {"message": "Session deleted"}
    else:
        raise HTTPException(status_code=404, detail="Session not found")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
