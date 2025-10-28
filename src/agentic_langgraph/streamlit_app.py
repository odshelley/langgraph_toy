"""
Streamlit frontend for the agentic LangGraph framework.
"""

import streamlit as st
import requests
import json
from typing import Dict, Any

# FastAPI backend URL
API_BASE_URL = "http://localhost:8000"

def call_api(endpoint: str, method: str = "GET", data: Dict = None) -> Dict[str, Any]:
    """Helper function to call FastAPI backend."""
    url = f"{API_BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return {"error": str(e)}

def display_messages(messages):
    """Display workflow messages in a nice format."""
    for msg in messages:
        role = msg.get("role", "system")
        content = msg.get("content", "")
        
        if role == "user":
            st.chat_message("user").write(content)
        elif role == "assistant":
            st.chat_message("assistant").write(content)
        else:
            st.info(f"**{role.title()}**: {content}")

def main():
    st.title("🤖 Agentic LangGraph Workflow")
    st.markdown("Interactive AI workflow with interrupts")
    
    # Initialize session state
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "workflow_status" not in st.session_state:
        st.session_state.workflow_status = None
    
    # Sidebar for session management
    with st.sidebar:
        st.header("Session Management")
        
        # Show current session
        if st.session_state.session_id:
            st.success(f"Session: {st.session_state.session_id[:8]}...")
            
            if st.button("🗑️ Clear Session"):
                if st.session_state.session_id:
                    call_api(f"/session/{st.session_state.session_id}", "DELETE")
                st.session_state.session_id = None
                st.session_state.workflow_status = None
                st.rerun()
        
        # Show active sessions
        st.subheader("Active Sessions")
        sessions_response = call_api("/active_sessions")
        
        if "sessions" in sessions_response:
            for session in sessions_response["sessions"]:
                with st.expander(f"Session {session['session_id'][:8]}..."):
                    st.write(f"Status: {session['status']}")
                    st.write(f"Step: {session['current_step']}")
                    st.write(f"Created: {session['created_at']}")
    
    # Main workflow interface
    st.header("Workflow Interface")
    
    # Question input (only show if no active session)
    if not st.session_state.session_id:
        st.subheader("Start New Workflow")
        
        question = st.text_area(
            "Enter your question:",
            placeholder="What would you like the AI agent to help you with?",
            height=100
        )
        
        col1, col2 = st.columns([1, 4])
        
        with col1:
            if st.button("🚀 Start Workflow", disabled=not question.strip()):
                with st.spinner("Starting workflow..."):
                    response = call_api(
                        "/start_workflow",
                        "POST",
                        {"question": question.strip()}
                    )
                    
                    if "session_id" in response:
                        st.session_state.session_id = response["session_id"]
                        st.session_state.workflow_status = response
                        st.success("Workflow started!")
                        st.rerun()
                    else:
                        st.error("Failed to start workflow")
    
    # Show workflow status and messages
    if st.session_state.session_id:
        st.subheader("Workflow Progress")
        
        # Get current status
        with st.spinner("Checking workflow status..."):
            status_response = call_api(f"/workflow_status/{st.session_state.session_id}")
        
        if "error" not in status_response:
            st.session_state.workflow_status = status_response
            
            # Status indicator
            status = status_response["status"]
            current_step = status_response["current_step"]
            
            if status == "interrupted":
                st.warning(f"⏸️ **Workflow Paused** - Step: {current_step}")
            elif status == "completed":
                st.success(f"✅ **Workflow Completed** - Step: {current_step}")
            elif status == "running":
                st.info(f"🏃 **Workflow Running** - Step: {current_step}")
            else:
                st.error(f"❌ **Workflow Error** - Step: {current_step}")
            
            # Progress visualization
            steps = ["process_question", "analysis", "final_response", "completed"]
            current_index = steps.index(current_step) if current_step in steps else 0
            
            progress_cols = st.columns(len(steps))
            for i, step in enumerate(steps):
                with progress_cols[i]:
                    if i <= current_index:
                        if i == current_index and status == "interrupted":
                            st.markdown(f"🔄 **{step.replace('_', ' ').title()}**")
                        else:
                            st.markdown(f"✅ {step.replace('_', ' ').title()}")
                    else:
                        st.markdown(f"⭕ {step.replace('_', ' ').title()}")
            
            # Display messages
            st.subheader("Workflow Messages")
            messages = status_response.get("messages", [])
            
            if messages:
                display_messages(messages)
            else:
                st.info("No messages yet...")
            
            # Continue button (only show if interrupted)
            if status == "interrupted" and status_response.get("needs_user_input", False):
                st.subheader("🤔 What would you like to do?")
                
                st.info("The workflow has analyzed your question. Choose your next step:")
                
                # User decision options
                decision = st.radio(
                    "Choose an option:",
                    ["✅ Continue to final response", 
                     "📝 Provide additional context and re-analyze", 
                     "🛑 Stop here"],
                    index=0
                )
                
                additional_context = ""
                if "additional context" in decision.lower():
                    st.subheader("💬 Additional Context")
                    additional_context = st.text_area(
                        "What additional information would help improve the analysis?",
                        placeholder="e.g., 'I'm specifically interested in the business applications...' or 'Please focus on the technical implementation details...'",
                        height=100
                    )
                    
                    if not additional_context.strip():
                        st.warning("Please provide some additional context before continuing.")
                        st.stop()
                
                # Action button
                if st.button("🚀 Execute Decision", type="primary"):
                    if "Continue to final response" in decision:
                        decision_value = "continue"
                    elif "additional context" in decision.lower():
                        decision_value = "provide_context"
                    else:
                        decision_value = "stop"
                    
                    if decision_value == "stop":
                        call_api(f"/session/{st.session_state.session_id}", "DELETE")
                        st.session_state.session_id = None
                        st.session_state.workflow_status = None
                        st.info("Workflow stopped and session cleared.")
                        st.rerun()
                    else:
                        with st.spinner("Processing your decision..."):
                            continue_response = call_api(
                                "/continue_workflow",
                                "POST",
                                {
                                    "session_id": st.session_state.session_id,
                                    "decision": decision_value,
                                    "additional_context": additional_context if additional_context else None
                                }
                            )
                            
                            if "error" not in continue_response:
                                if decision_value == "provide_context":
                                    st.success("Re-analyzing with your additional context!")
                                else:
                                    st.success("Continuing to final response!")
                                st.rerun()
                            else:
                                st.error("Failed to process your decision")

if __name__ == "__main__":
    main()
