"""
LangGraph workflow with proper conditional edges - following best practices.
"""

from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt
from langchain_core.messages import HumanMessage, SystemMessage
from .state import AgentState
from .llm_config import get_default_llm

# Initialize the LLM with automatic fallback
llm = get_default_llm()

def process_question_node(state: AgentState) -> Dict[str, Any]:
    """Process the initial question using LLM."""
    question = state.get("question", "")
    
    if not question:
        return {
            "messages": [{"role": "assistant", "content": "❌ No question provided"}],
            "current_step": "error"
        }
    
    # Use LLM to understand and categorize the question
    messages = [
        SystemMessage(content="""You are an AI assistant that helps analyze and understand user questions. 
        Your job is to:
        1. Understand what the user is asking
        2. Categorize the type of question (factual, creative, analytical, procedural, etc.)
        3. Identify key topics and concepts
        4. Assess the complexity level
        5. Prepare a brief summary of what you understand
        
        Keep your response concise, structured, and professional."""),
        HumanMessage(content=f"Please analyze this question: {question}")
    ]
    
    try:
        response = llm.invoke(messages)
        analysis = response.content
        
        return {
            "messages": [{"role": "assistant", "content": f"📝 **Question Analysis**\n\n{analysis}"}],
            "current_step": "question_processed"
        }
    except Exception as e:
        return {
            "messages": [{"role": "assistant", "content": f"❌ Error processing question: {str(e)}"}],
            "current_step": "error"
        }

def analysis_node(state: AgentState) -> Dict[str, Any]:
    """Perform initial strategic analysis using LLM."""
    question = state.get("question", "")
    
    # Get the previous messages for context
    previous_messages = state.get("messages", [])
    context = "\n".join([msg.get("content", "") for msg in previous_messages])
    
    messages = [
        SystemMessage(content="""You are an expert analyst. Provide a detailed analytical breakdown including:
        
        1. **Key Concepts**: Main topics and themes involved
        2. **Approach Strategy**: Best methods to answer this question
        3. **Information Needs**: What additional context might help
        4. **Complexity Assessment**: How challenging this question is
        5. **Response Structure**: How to organize the final answer
        6. **Potential Challenges**: Any difficulties or nuances to address
        
        Be thorough but organized. Use markdown formatting for clarity."""),
        HumanMessage(content=f"""
        Original Question: {question}

        Previous Analysis: {context}

        Please provide your detailed strategic analysis:
        """)
    ]
    
    # First, run the LLM analysis
    try:
        response = llm.invoke(messages)
        analysis = response.content
        
        # Add the analysis message to state first
        updated_messages = state.get("messages", []) + [{"role": "assistant", "content": f"🔍 **Strategic Analysis**\n\n{analysis}"}]
        
    except Exception as e:
        return {
            "messages": [{"role": "assistant", "content": f"❌ Error in analysis: {str(e)}"}],
            "current_step": "error"
        }
    
    # Use LangGraph interrupt for user decision
    user_input = interrupt("Analysis complete! What would you like to do?")
    
    # Process the user input (will be the resume payload from API)
    if isinstance(user_input, dict):
        decision = user_input.get("decision", "continue")
        additional_context = user_input.get("additional_context", "")
    else:
        # Fallback for simple values
        decision = str(user_input) if user_input else "continue"
        additional_context = ""
    
    return {
        "messages": updated_messages,
        "current_step": "analysis_complete", 
        "user_decision": decision,
        "additional_context": additional_context
    }

def final_response_node(state: AgentState) -> Dict[str, Any]:
    """Generate final comprehensive response using LLM."""
    question = state.get("question", "")
    
    # Get all previous context
    previous_messages = state.get("messages", [])
    context = "\n".join([msg.get("content", "") for msg in previous_messages])
    
    messages = [
        SystemMessage(content="""You are a knowledgeable AI assistant. Based on the question and all the analysis 
        that has been conducted, provide a comprehensive, helpful, and well-structured response to the user's original question.

        Make your response:
        1. **Direct and Relevant**: Address the original question clearly
        2. **Well-Structured**: Use headers, lists, and clear organization
        3. **Comprehensive**: Cover all important aspects thoroughly
        4. **Educational**: Explain concepts clearly with examples
        5. **Engaging**: Use analogies, examples, or interesting facts when helpful
        6. **Actionable**: Include practical advice or next steps when appropriate
        
        Use markdown formatting for excellent readability. This is your final response to the user."""),
        HumanMessage(content=f"""
        ORIGINAL QUESTION: {question}

        ANALYSIS CONTEXT: {context}

        Please provide your final comprehensive response to the user's question. Make it excellent:
        """)
            ]
    
    try:
        response = llm.invoke(messages)
        final_answer = response.content
        
        return {
            "messages": [{"role": "assistant", "content": f"💡 **Final Response**\n\n{final_answer}"}],
            "current_step": "completed"
        }
    except Exception as e:
        return {
            "messages": [{"role": "assistant", "content": f"❌ Error generating response: {str(e)}"}],
            "current_step": "error"
        }


def re_analysis_node(state: AgentState) -> Dict[str, Any]:
    """Re-run analysis with additional user context."""
    question = state.get("question", "")
    additional_context = state.get("additional_context", "")
    
    if not additional_context:
        return {
            "messages": [{"role": "assistant", "content": "❌ No additional context provided for re-analysis"}],
            "current_step": "error"
        }
    
    # Get all previous context
    previous_messages = state.get("messages", [])
    context = "\n".join([msg.get("content", "") for msg in previous_messages])
    
    messages = [
        SystemMessage(content="""You are an expert analyst. The user has provided additional context 
        to help you better understand and analyze their question. 
        
        Re-analyze the original question incorporating this new information:
        1. **Updated Understanding**: How does the new context change your understanding?
        2. **Refined Analysis**: Updated key concepts and approach
        3. **Better Strategy**: Improved methods based on additional context
        4. **Enhanced Focus**: More targeted response plan
        
        Use markdown formatting and be thorough."""),
        HumanMessage(content=f"""
        Original Question: {question}

        Previous Analysis: {context}

        NEW CONTEXT FROM USER: {additional_context}

        Please provide your updated analysis incorporating this new context:
        """)
            ]
    
    try:
        response = llm.invoke(messages)
        analysis = response.content
        
        return {
            "messages": [{"role": "assistant", "content": f"🔄 **Re-Analysis with Your Context**\n\n{analysis}"}],
            "current_step": "re_analysis_complete",
            "additional_context": ""  # Clear the context after using it
        }
    except Exception as e:
        return {
            "messages": [{"role": "assistant", "content": f"❌ Error in re-analysis: {str(e)}"}],
            "current_step": "error"
        }

def user_decision_router(state: AgentState) -> Literal["final_response", "re_analysis", "__end__"]:
    """Route based on user decision after interrupt."""
    user_decision = state.get("user_decision", "continue")
    additional_context = state.get("additional_context", "")
    
    # Smart routing: If we have additional_context, user wants re-analysis
    if additional_context and additional_context.strip():
        return "re_analysis"
    elif user_decision == "provide_context":
        return "re_analysis"
    elif user_decision == "stop":
        return "__end__"
    else:
        return "final_response"

def create_workflow() -> StateGraph:
    """Create the agentic LangGraph workflow with conditional routing."""
    
    # Create the graph
    workflow = StateGraph(AgentState)
    
    # Add all nodes
    workflow.add_node("process_question", process_question_node)
    workflow.add_node("analysis", analysis_node)
    workflow.add_node("re_analysis", re_analysis_node)
    workflow.add_node("final_response", final_response_node)
    
    # Simple edges
    workflow.add_edge("process_question", "analysis")
    workflow.add_edge("re_analysis", "final_response")  
    workflow.add_edge("final_response", END)
    
    workflow.add_conditional_edges(
        "analysis",  # From the analysis node (after interrupt)
        user_decision_router,  # Use this function to decide
        {
            "final_response": "final_response",
            "re_analysis": "re_analysis",
            "__end__": END
        }
    )
    
    # Set entry point
    workflow.set_entry_point("process_question")
    
    # Add memory for checkpointing
    memory = MemorySaver()
    
    # Compile workflow with checkpointer (interrupt is handled by interrupt() calls)
    return workflow.compile(checkpointer=memory)

# Create the workflow instance
default_workflow = create_workflow()
