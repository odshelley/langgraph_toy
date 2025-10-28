# 🤖 Agentic LangGraph Framework

A modern 3-tier AI-powered framework combining **Streamlit** frontend, **FastAPI** backend, and **LangGraph** workflow engine with intelligent **LLM integration**.

## 🏗️ Architecture

```
┌─────────────────┐    HTTP    ┌─────────────────┐    Python    ┌──────────────────┐
│   Streamlit     │◄──────────►│    FastAPI      │◄─────────────►│    LangGraph     │
│   Frontend      │   Requests │    Backend      │   Function    │    Workflow      │
│                 │            │                 │   Calls       │                  │
│ • User Input    │            │ • REST API      │               │ • State Management│
│ • Progress UI   │            │ • Session Mgmt  │               │ • LLM Nodes      │
│ • Interrupts    │            │ • Error Handling│               │ • Interrupts     │
└─────────────────┘            └─────────────────┘               └──────────────────┘
                                                                          │
                                                                          ▼
                                                                 ┌──────────────────┐
                                                                 │   LLM Providers  │
                                                                 │                  │
                                                                 │ • OpenAI GPT     │
                                                                 │ • Anthropic      │  
                                                                 │ • Groq          │
                                                                 │ • Ollama (Local) │
                                                                 │ • Mock (Testing) │
                                                                 └──────────────────┘
```

## ✨ Features

- **🚀 Smart LLM Integration**: Automatic provider detection with fallbacks
- **⚡ Interactive Workflows**: Built-in interrupts for user control  
- **🔄 Session Management**: Persistent state across interactions
- **🎯 Multi-Provider Support**: OpenAI, Anthropic, Groq, Ollama, and Mock LLMs
- **📊 Real-time UI**: Live progress tracking and decision points
- **🛠️ Modern Stack**: FastAPI + Streamlit + LangGraph + LangChain
- **📦 uv Package Manager**: Fast, modern Python dependency management

## 🚦 Quick Start

### 1. Installation

```bash
# Clone and setup
git clone <your-repo>
cd agentic

# Install with uv (recommended)
uv sync

# Or with pip
pip install -e .
```

### 2. LLM Configuration

```bash
# Copy environment template
cp .env.example .env

# Add your API key(s) to .env
echo "OPENAI_API_KEY=your_key_here" >> .env
```

**Supported Providers:**
- **OpenAI**: Most reliable, requires API key
- **Anthropic**: Claude models, requires API key  
- **Groq**: Fast inference, requires API key
- **Ollama**: Local models, requires local installation
- **Mock**: Testing without API keys

### 3. Start the System

```bash
# Terminal 1: Start FastAPI backend
uv run python run_api.py

# Terminal 2: Start Streamlit frontend  
uv run python run_streamlit.py
```

### 4. Use the Application

1. **Open Streamlit**: http://localhost:8501
2. **Ask a Question**: Enter any question in the text area
3. **Watch AI Analysis**: See real-time LLM-powered analysis
4. **Make Decisions**: Choose to continue or stop at interrupts
5. **Get Smart Responses**: Receive comprehensive AI-generated answers

## 🧠 How It Works

### Intelligent Workflow Steps

1. **Question Processing** 🔍
   - LLM analyzes and categorizes your question
   - Identifies key concepts and complexity level
   - Provides initial understanding summary

2. **Strategic Analysis** 📊  
   - Deep dive analysis of the question
   - Approach strategy and information needs
   - Complexity assessment and response planning

3. **🛑 Interrupt Point** ⚠️
   - **Automatic pause** before final response
   - User decides: Continue or Stop
   - Review analysis and provide additional input

4. **Final Response** 💡
   - Comprehensive, well-structured answer
   - Uses all previous context and analysis
   - Educational, engaging, and actionable

### LLM Provider Auto-Detection

The system automatically chooses the best available LLM:

```python
# Priority order:
1. OpenAI (if OPENAI_API_KEY set)
2. Anthropic (if ANTHROPIC_API_KEY set)  
3. Groq (if GROQ_API_KEY set)
4. Ollama (if running locally)
5. Mock LLM (for testing)
```

## 🔧 API Endpoints

### FastAPI Backend (http://localhost:8000)

```bash
# Start a workflow
POST /start_workflow
{
  "question": "What is machine learning?",
  "session_id": "optional-session-id"  
}

# Continue after interrupt
POST /continue_workflow  
{
  "session_id": "your-session-id",
  "decision": "continue"
}

# Check status
GET /workflow_status/{session_id}

# API Documentation
GET /docs
```

## 🛠️ Development

### Project Structure

```
agentic/
├── src/agentic_langgraph/
│   ├── __init__.py           # Package initialization
│   ├── state.py              # State management & typing  
│   ├── workflow.py           # LangGraph workflow with LLM nodes
│   ├── api.py                # FastAPI backend server
│   ├── streamlit_app.py      # Streamlit frontend
│   ├── tools.py              # Tool registry and base classes
│   └── llm_config.py         # Multi-provider LLM configuration
├── run_api.py                # FastAPI launcher
├── run_streamlit.py          # Streamlit launcher  
├── pyproject.toml            # Dependencies and config
└── .env.example              # Environment template
```

### Key Components

**State Management** (`state.py`)
```python
class AgentState(TypedDict):
    question: str
    messages: List[Dict[str, str]]
    current_step: str
    session_id: Optional[str]
```

**LLM Configuration** (`llm_config.py`)
```python
# Automatic provider selection
llm = get_default_llm()

# Or specify provider
llm = get_llm("openai")  # openai, anthropic, groq, ollama, mock
```

**Workflow Interrupts** (`workflow.py`)
```python
# Workflow pauses BEFORE final_response node
workflow.compile(
    checkpointer=memory, 
    interrupt_before=["final_response"]
)
```

### Adding Custom Nodes

```python
def custom_node(state: AgentState) -> Dict[str, Any]:
    """Your custom processing logic with LLM."""
    from .llm_config import get_default_llm
    
    llm = get_default_llm()
    response = llm.invoke([HumanMessage(content="Your prompt")])
    
    return {
        "messages": [{"role": "assistant", "content": response.content}],
        "current_step": "custom_complete"
    }

# Add to workflow
workflow.add_node("custom", custom_node)
workflow.add_edge("previous_node", "custom")
```

## 🧪 Testing

### Test with Mock LLM (No API Key Required)

```bash
# Set mock provider in .env
echo "LLM_PROVIDER=mock" >> .env

# Start system and test workflow
uv run python run_api.py &
uv run python run_streamlit.py
```

### Test with Real LLM

```bash
# Add your API key
echo "OPENAI_API_KEY=sk-..." >> .env

# System will automatically use OpenAI
uv run python run_api.py &
uv run python run_streamlit.py
```

## 🚨 Troubleshooting

### Common Issues

**"No LLM provider configured"**
- Add API key to `.env` file
- Or set `LLM_PROVIDER=mock` for testing

**Import errors**
- Run `uv sync` to install dependencies
- Ensure you're in the project directory

**FastAPI not starting**  
- Check port 8000 is available
- Look for error messages in terminal

**Streamlit connection failed**
- Ensure FastAPI is running first
- Check http://localhost:8000/health

### Getting Help

1. Check the FastAPI docs: http://localhost:8000/docs
2. View logs in both terminal windows
3. Test with mock LLM first to isolate issues
4. Verify all dependencies with `uv sync`

## 🎯 Use Cases

- **📚 Educational Q&A**: Interactive learning with smart analysis
- **🔬 Research Assistant**: Multi-step research with human oversight
- **🤖 AI Prototyping**: Test LLM workflows with interrupts
- **�� Data Analysis**: Step-by-step analysis with user validation
- **💡 Creative Writing**: Collaborative AI writing with checkpoints

## 🌟 Next Steps

- Add more LLM providers (Cohere, Azure OpenAI)
- Implement tool calling capabilities  
- Add vector database integration
- Build custom agent personalities
- Create workflow templates
- Add conversation memory

---

**Happy building with Agentic LangGraph!** 🚀✨
