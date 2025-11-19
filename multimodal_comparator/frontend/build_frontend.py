#!/usr/bin/env python3
"""
Frontend Build Script
Automates the frontend build process for static deployment
"""

import subprocess
import sys
import shutil
import os
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_command(cmd, cwd=None):
    """Run a command and return success status"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, check=True, 
                              capture_output=True, text=True)
        logger.info(f"✅ Command succeeded: {cmd}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Command failed: {cmd}")
        logger.error(f"Error: {e.stderr}")
        return False

def build_frontend():
    """Build the frontend for production"""
    logger.info("🏗️ Building frontend for production...")
    
    # Check if Node.js is available
    if not run_command("node --version"):
        logger.error("❌ Node.js is required but not found")
        return False
    
    # Check if npm is available
    if not run_command("npm --version"):
        logger.error("❌ npm is required but not found")
        return False
    
    # Install dependencies
    logger.info("📦 Installing dependencies...")
    if not run_command("npm install"):
        logger.error("❌ Failed to install dependencies")
        return False
    
    # Build the project
    logger.info("🔨 Building React application...")
    if not run_command("npm run build"):
        logger.error("❌ Failed to build React application")
        return False
    
    # Move built files to static directory
    logger.info("📁 Moving built files to static directory...")
    
    # Create static directory
    static_dir = Path("static")
    static_dir.mkdir(exist_ok=True)
    
    # Remove existing dist if it exists
    dist_dir = static_dir / "dist"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    
    # Copy built files
    built_dir = Path("dist")
    if built_dir.exists():
        shutil.copytree(built_dir, dist_dir)
        logger.info("✅ Built files copied to static/dist/")
    else:
        logger.error("❌ Build directory 'dist' not found")
        return False
    
    logger.info("🎉 Frontend build completed successfully!")
    logger.info("🌐 The backend can now serve the static frontend")
    return True

def main():
    """Main build process"""
    logger.info("🚀 Starting frontend build process...")
    
    if build_frontend():
        logger.info("✅ Build process completed successfully")
        logger.info("💡 You can now run: python main_fastapi.py")
        logger.info("💡 Or use: start_frontend_static.bat")
    else:
        logger.error("❌ Build process failed")
        sys.exit(1)

if __name__ == "__main__":
    main()