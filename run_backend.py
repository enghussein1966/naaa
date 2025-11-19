#!/usr/bin/env python3
"""
Launcher script for the FastAPI backend.
This script properly imports and runs the backend application.
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from backend import main

if __name__ == "__main__":
    # Import uvicorn and run the app
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)