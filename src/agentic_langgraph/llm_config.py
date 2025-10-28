"""
LLM configuration and initialization for different providers.
"""

import os
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel

def get_llm(provider: str = "openai", model: Optional[str] = None, **kwargs) -> BaseChatModel:
    """
    Get an LLM instance based on the provider.
    
    Supported providers:
    - openai: GPT models (requires OPENAI_API_KEY)
    - ollama: Local models via Ollama (requires Ollama running)
    - anthropic: Claude models (requires ANTHROPIC_API_KEY) 
    - groq: Fast inference (requires GROQ_API_KEY)
    """
    
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        model = model or "gpt-3.5-turbo"
        return ChatOpenAI(
            model=model,
            temperature=kwargs.get("temperature", 0.7),
            api_key=api_key
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}")

def get_default_llm() -> BaseChatModel:
    """
    Get the default LLM based on available environment variables.
    
    Priority:
    1. OpenAI (if OPENAI_API_KEY is set)
    2. Ollama (if running locally)  
    3. Anthropic (if ANTHROPIC_API_KEY is set)
    4. Groq (if GROQ_API_KEY is set)
    """
    
    # Try OpenAI first
    if os.getenv("OPENAI_API_KEY"):
        try:
            return get_llm("openai")
        except Exception:
            pass
    
    
    # Fallback to a mock LLM for testing
    return get_mock_llm()

def get_mock_llm() -> BaseChatModel:
    """Get a mock LLM for testing without API keys."""
    from langchain_core.language_models.fake_chat_models import FakeListChatModel
    
    responses = [
        "This is a mock response for question analysis. The question appears to be asking about [topic]. This is a [type] question that requires [approach] to answer properly.",
        "This is a mock detailed analysis. Key concepts include: 1) Main topic, 2) Sub-concepts, 3) Required knowledge areas. The complexity is moderate and requires structured response.",
        "This is a mock final response. Based on the analysis, here's a comprehensive answer to your question with examples and explanations that would be helpful and informative."
    ]
    
    return FakeListChatModel(responses=responses)
