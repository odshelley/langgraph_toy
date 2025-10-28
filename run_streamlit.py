#!/usr/bin/env python3
"""
Script to run the Streamlit frontend.
"""

import streamlit.web.cli as stcli
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

if __name__ == "__main__":
    print("🎨 Starting Streamlit frontend...")
    print("📍 App will be available at: http://localhost:8501")
    
    # Set the path to the streamlit app
    app_path = "src/agentic_langgraph/streamlit_app.py"
    
    if not os.path.exists(app_path):
        print(f"❌ Error: {app_path} not found")
        sys.exit(1)
    
    sys.argv = ["streamlit", "run", app_path, "--server.port", "8501"]
    stcli.main()
