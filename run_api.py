#!/usr/bin/env python3
"""
Script to run the FastAPI server.
"""

import uvicorn
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

if __name__ == "__main__":
    print("🚀 Starting FastAPI server...")
    print("📍 API docs available at: http://localhost:8000/docs")
    uvicorn.run("src.agentic_langgraph.api:app", host="0.0.0.0", port=8000, reload=True)
