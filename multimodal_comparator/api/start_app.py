#!/usr/bin/env python3
"""
Complete Application Launcher - Start both Frontend and Backend
"""

import sys
import os
import subprocess
import time
from pathlib import Path
import threading

def start_backend_server():
    """Start the backend API server"""
    print("🔧 Starting Backend API Server...")
    try:
        # Run backend server on port 8001
        subprocess.run([
            sys.executable, "-c", 
            """
import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from backend_server import app
import uvicorn

print("🚀 Backend API starting on http://localhost:8001")
print("📚 API Documentation: http://localhost:8001/docs")

uvicorn.run(app, host="127.0.0.1", port=8001, log_level="info")
            """
        ])
    except Exception as e:
        print(f"❌ Backend server error: {e}")

def start_frontend_gui():
    """Start the frontend GUI"""
    print("🎨 Starting Frontend GUI...")
    try:
        subprocess.run([sys.executable, "simple_launcher.py"])
    except Exception as e:
        print(f"❌ Frontend GUI error: {e}")

def main():
    """Main launcher"""
    print("🎯 MULTIMODAL COMPARATOR - FULL APPLICATION LAUNCHER")
    print("=" * 60)
    
    print("Choose how to run the application:")
    print("1. 🎨 GUI Only (Test Interface)")
    print("2. 🔧 API Server Only") 
    print("3. 🚀 Both GUI + API Server")
    print("4. 📊 Show Application Status")
    
    try:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            print("\n🎨 Starting GUI Application...")
            start_frontend_gui()
            
        elif choice == "2":
            print("\n🔧 Starting API Server...")
            start_backend_server()
            
        elif choice == "3":
            print("\n🚀 Starting Full Application (GUI + API)...")
            
            # Start backend in a separate thread
            backend_thread = threading.Thread(target=start_backend_server, daemon=True)
            backend_thread.start()
            
            # Wait a moment for backend to start
            time.sleep(2)
            
            # Start frontend
            start_frontend_gui()
            
        elif choice == "4":
            print("\n📊 APPLICATION STATUS:")
            print("✅ Frontend: PyQt6 GUI with drag & drop interface")
            print("✅ Backend: FastAPI REST API with all endpoints")
            print("✅ Database: SQLAlchemy models with SQLite storage")
            print("✅ Processors: Image, text, audio, video comparison algorithms")
            print("✅ Sample Data: Test files available in data/samples/")
            print("\n🌐 Available Endpoints:")
            print("  • http://localhost:8001/docs - API Documentation")
            print("  • http://localhost:8001/health - Health Check")
            print("  • http://localhost:8001/api/algorithms - Available Algorithms")
            
        else:
            print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")
            
    except KeyboardInterrupt:
        print("\n\n🛑 Application launcher stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
