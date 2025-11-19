#!/usr/bin/env python3
"""
Simple Windows Executable Builder - Create standalone EXE
This creates a working Windows executable for the Admin Training Dashboard
"""

import os
import sys
import subprocess
from pathlib import Path

def build_simple_exe():
    """Build a simple executable using PyInstaller"""
    
    print("Building Windows Executable for Admin Training Dashboard...")
    print("=" * 60)
    
    # Check if api_main.py exists
    if not os.path.exists('api_main.py'):
        print("[ERROR] api_main.py not found in current directory")
        print("Please run this script from the project root directory")
        return False
    
    # Install PyInstaller
    print("[SETUP] Installing PyInstaller...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
    except subprocess.CalledProcessError:
        print("[ERROR] Failed to install PyInstaller")
        return False
    
    # Build executable with simple command
    print("[BUILD] Creating executable...")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onedir",  # Create one directory instead of one file
        "--console",  # Keep console window
        "--name", "AdminTrainingDashboard",
        "--add-data", "core;core",
        "--add-data", "database;database", 
        "--add-data", "api;api",
        "--add-data", "training;training",
        "--add-data", "monitoring;monitoring",
        "--hidden-import", "uvicorn",
        "--hidden-import", "fastapi",
        "--hidden-import", "sqlalchemy.dialects.sqlite",
        "--hidden-import", "passlib.handlers.bcrypt",
        "--hidden-import", "jose",
        "--hidden-import", "celery",
        "--hidden-import", "redis",
        "--hidden-import", "prometheus_client",
        "api_main.py"
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("[SUCCESS] Executable created successfully!")
        
        # Check if dist directory was created
        dist_dir = Path("dist/AdminTrainingDashboard")
        if dist_dir.exists():
            exe_path = dist_dir / "AdminTrainingDashboard.exe"
            if exe_path.exists():
                print(f"[FOUND] Executable: {exe_path}")
                print(f"[SIZE] Size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
                
                # Create launcher script
                create_launcher_script(dist_dir)
                
                print("\\n[COMPLETE] Windows executable is ready!")
                print(f"[LOCATION] {dist_dir}")
                print("[USAGE] Run AdminTrainingDashboard.exe to start the application")
                return True
            else:
                print("[ERROR] Executable file not found after build")
                return False
        else:
            print("[ERROR] Distribution directory not created")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Build failed: {e}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False

def create_launcher_script(dist_dir):
    """Create a simple launcher script"""
    
    launcher_content = '''@echo off
title Admin Training Dashboard
echo.
echo Admin Training Dashboard - Starting...
echo.

REM Change to executable directory
cd /d "%~dp0"

REM Start the main application
echo [START] Starting Admin Training Dashboard...
AdminTrainingDashboard.exe

echo.
echo [INFO] Application has stopped.
echo [INFO] You can now close this window.
pause
'''
    
    launcher_path = dist_dir / "start.bat"
    with open(launcher_path, 'w') as f:
        f.write(launcher_content)
    
    print(f"[CREATED] Launcher script: {launcher_path}")

def main():
    """Main function"""
    
    print("Simple Windows EXE Builder")
    print("=" * 40)
    print("This will create a standalone Windows executable.")
    print("")
    
    success = build_simple_exe()
    
    if success:
        print("\\n" + "=" * 60)
        print("SUCCESS! Your Windows executable is ready!")
        print("=" * 60)
        print("")
        print("Next steps:")
        print("1. Navigate to the 'dist/AdminTrainingDashboard' directory")
        print("2. Run 'AdminTrainingDashboard.exe' to start the application")
        print("3. The application will start on http://localhost:8000")
        print("4. Login with: admin@example.com / admin123")
        print("")
        print("Note: This executable includes the backend API server.")
        print("For the full dashboard, you'll also need the React frontend.")
    else:
        print("\\n[FAILED] Build process failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()