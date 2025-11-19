#!/usr/bin/env python3
"""
Multimodal Comparator - Simple Application Runner
Quick start script for the full-stack application
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def print_banner():
    """Print application banner"""
    banner = """
    ███╗   ███╗██╗   ██╗██╗  ████████╗██╗███╗   ███╗ ██████╗ ██████╗  █████╗ ██╗     
    ████╗ ████║██║   ██║██║  ╚══██╔══╝██║████╗ ████║██╔═══██╗██╔══██╗██╔══██╗██║     
    ██╔████╔██║██║   ██║██║     ██║   ██║██╔████╔██║██║   ██║██║  ██║███████║██║     
    ██║╚██╔╝██║██║   ██║██║     ██║   ██║██║╚██╔╝██║██║   ██║██║  ██║██╔══██║██║     
    ██║ ╚═╝ ██║╚██████╔╝███████╗██║   ██║██║ ╚═╝ ██║╚██████╔╝██████╔╝██║  ██║███████╗
    ╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚═╝   ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
    
    ██████╗ ██████╗ ███╗   ███╗██████╗  █████╗ ██████╗  █████╗ ████████╗ ██████╗ ██████╗ 
    ██╔════╝██╔═══██╗████╗ ████║██╔══██╗██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝██╔═══██╗██╔══██╗
    ██║     ██║   ██║██╔████╔██║██████╔╝███████║██████╔╝███████║   ██║   ██║   ██║██████╔╝
    ██║     ██║   ██║██║╚██╔╝██║██╔═══╝ ██╔══██║██╔══██╗██╔══██║   ██║   ██║   ██║██╔══██╗
    ╚██████╗╚██████╔╝██║ ╚═╝ ██║██║     ██║  ██║██║  ██║██║  ██║   ██║   ╚██████╔╝██║  ██║
     ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝
    """
    print(banner)
    print("=" * 80)
    print("                           FULL-STACK APPLICATION LAUNCHER")
    print("=" * 80)
    print()

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ ERROR: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} found")
    
    # Check Node.js
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ ERROR: Node.js is not installed")
            print("   Please install Node.js from https://nodejs.org")
            return False
        print(f"✅ Node.js {result.stdout.strip()} found")
    except FileNotFoundError:
        print("❌ ERROR: Node.js is not installed")
        print("   Please install Node.js from https://nodejs.org")
        return False
    
    # Check npm
    try:
        result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ ERROR: npm is not installed")
            print("   Please install npm (comes with Node.js)")
            return False
        print(f"✅ npm {result.stdout.strip()} found")
    except FileNotFoundError:
        print("❌ ERROR: npm is not installed")
        print("   Please install npm (comes with Node.js)")
        return False
    
    return True

def install_dependencies():
    """Install frontend and backend dependencies"""
    print("\n📦 Installing dependencies...")
    
    # Install frontend dependencies
    print("   Installing frontend dependencies...")
    try:
        result = subprocess.run(['npm', 'install'], check=True, capture_output=True, text=True)
        print("   ✅ Frontend dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ ERROR: Failed to install frontend dependencies")
        print(f"   {e.stderr}")
        return False
    
    # Install backend dependencies
    print("   Installing backend dependencies...")
    backend_dir = Path(__file__).parent / "backend"
    try:
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ], cwd=backend_dir, check=True, capture_output=True, text=True)
        print("   ✅ Backend dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ ERROR: Failed to install backend dependencies")
        print(f"   Trying with --user flag...")
        try:
            result = subprocess.run([
                sys.executable, '-m', 'pip', 'install', '--user', '-r', 'requirements.txt'
            ], cwd=backend_dir, check=True, capture_output=True, text=True)
            print("   ✅ Backend dependencies installed (with --user)")
        except subprocess.CalledProcessError:
            print(f"   ❌ ERROR: Still failed to install backend dependencies")
            return False
    
    return True

def setup_database():
    """Initialize the database"""
    print("\n🗄️  Setting up database...")
    backend_dir = Path(__file__).parent / "backend"
    
    try:
        # Change to backend directory and initialize database
        os.chdir(backend_dir)
        
        # Import and initialize database
        from app import app, db
        with app.app_context():
            db.create_all()
            print("   ✅ Database initialized successfully")
        
        # Change back to root directory
        os.chdir(Path(__file__).parent)
        return True
        
    except Exception as e:
        print(f"   ⚠️  WARNING: Database initialization failed: {e}")
        print("   Continuing anyway...")
        os.chdir(Path(__file__).parent)
        return True

def start_servers():
    """Start both frontend and backend servers"""
    print("\n🚀 Starting servers...")
    
    # Start backend server
    print("   Starting backend server on port 5000...")
    backend_dir = Path(__file__).parent / "backend"
    
    try:
        backend_process = subprocess.Popen([
            sys.executable, 'app.py'
        ], cwd=backend_dir)
        print("   ✅ Backend server started")
    except Exception as e:
        print(f"   ❌ ERROR: Failed to start backend server: {e}")
        return False
    
    # Wait a moment for backend to start
    print("   Waiting for backend to initialize...")
    time.sleep(3)
    
    # Start frontend server
    print("   Starting frontend server on port 3000...")
    try:
        frontend_process = subprocess.Popen([
            'npm', 'run', 'dev'
        ])
        print("   ✅ Frontend server started")
    except Exception as e:
        print(f"   ❌ ERROR: Failed to start frontend server: {e}")
        return False
    
    return True

def open_browser():
    """Open the application in the default browser"""
    print("\n🌐 Opening application in browser...")
    try:
        webbrowser.open('http://localhost:3000')
        print("   ✅ Browser opened")
    except Exception as e:
        print(f"   ⚠️  Could not open browser automatically: {e}")
        print("   Please manually open http://localhost:3000")

def main():
    """Main application runner"""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ System requirements not met. Please install missing dependencies.")
        input("Press Enter to exit...")
        return
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies. Please check the errors above.")
        input("Press Enter to exit...")
        return
    
    # Setup database
    setup_database()
    
    # Start servers
    if not start_servers():
        print("\n❌ Failed to start servers. Please check the errors above.")
        input("Press Enter to exit...")
        return
    
    # Open browser
    open_browser()
    
    # Success message
    print("\n" + "=" * 80)
    print("                              🎉 APPLICATION STARTED! 🎉")
    print("=" * 80)
    print()
    print("📱 Frontend:  http://localhost:3000")
    print("🔧 Backend:   http://localhost:5000")
    print("📊 API Docs:  http://localhost:5000/api/health")
    print()
    print("💡 TIP: Check the terminal for server logs")
    print("💡 TIP: Press Ctrl+C to stop the servers")
    print()
    print("=" * 80)
    print()
    
    # Keep the script running
    try:
        print("Press Ctrl+C to stop all servers...")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        print("✅ Application stopped")

if __name__ == "__main__":
    main()