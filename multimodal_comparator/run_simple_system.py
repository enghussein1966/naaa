#!/usr/bin/env python3
"""
Simple System Startup for Medical AI System
Simplified version without emojis for Windows compatibility
"""

import os
import sys
import subprocess
import time
import requests
import json
import logging
import signal
import threading
from typing import Dict, List, Any, Optional
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('simple_system.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class SimpleSystemStartup:
    """Simple system startup manager"""
    
    def __init__(self):
        self.processes = {}
        self.services_status = {}
        
    def check_prerequisites(self) -> bool:
        """Check basic prerequisites"""
        logger.info("Checking prerequisites...")
        
        # Check Python
        try:
            result = subprocess.run(['python', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"Python: {result.stdout.strip()}")
            else:
                logger.error("Python not found")
                return False
        except Exception as e:
            logger.error(f"Python check failed: {str(e)}")
            return False
            
        # Check pip
        try:
            result = subprocess.run(['python', '-m', 'pip', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                logger.info(f"pip: {result.stdout.strip()}")
            else:
                logger.error("pip not found")
                return False
        except Exception as e:
            logger.error(f"pip check failed: {str(e)}")
            return False
                
        return True
        
    def install_dependencies(self) -> bool:
        """Install Python dependencies"""
        logger.info("Installing Python dependencies...")
        
        try:
            # Install basic requirements
            result = subprocess.run([
                'python', '-m', 'pip', 'install', 
                'flask', 'flask-cors', 'flask-sqlalchemy', 'requests', 
                'numpy', 'pandas', 'scikit-learn', 'psutil'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("Dependencies installed successfully")
                return True
            else:
                logger.error(f"Failed to install dependencies: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Installation failed: {str(e)}")
            return False
    
    def start_flask_app(self) -> bool:
        """Start the main Flask application"""
        logger.info("Starting Flask application...")
        
        try:
            # Start Flask app in background
            process = subprocess.Popen([
                'python', 'app.py'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            self.processes['flask_app'] = process
            
            # Wait a bit for startup
            time.sleep(3)
            
            # Check if process is still running
            if process.poll() is None:
                logger.info("Flask application started successfully")
                return True
            else:
                stdout, stderr = process.communicate()
                logger.error(f"Flask app failed to start: {stderr.decode()}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to start Flask app: {str(e)}")
            return False
    
    def test_connectivity(self) -> bool:
        """Test if services are responding"""
        logger.info("Testing connectivity...")
        
        try:
            # Test Flask app
            response = requests.get('http://localhost:5000/api/health', timeout=5)
            if response.status_code == 200:
                logger.info("Flask app is responding")
                return True
            else:
                logger.error(f"Flask app returned status: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Connectivity test failed: {str(e)}")
            return False
    
    def print_summary(self):
        """Print system summary"""
        logger.info("=" * 50)
        logger.info("MEDICAL AI SYSTEM STARTUP SUMMARY")
        logger.info("=" * 50)
        logger.info("Services Status:")
        
        for service, process in self.processes.items():
            if process.poll() is None:
                logger.info(f"  {service}: RUNNING")
            else:
                logger.info(f"  {service}: STOPPED")
        
        logger.info("=" * 50)
        logger.info("Access URLs:")
        logger.info("  Main App: http://localhost:5000")
        logger.info("  Health Check: http://localhost:5000/api/health")
        logger.info("=" * 50)
    
    def cleanup(self):
        """Cleanup processes"""
        logger.info("Cleaning up processes...")
        
        for name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"Terminated {name}")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.info(f"Killed {name}")
            except Exception as e:
                logger.error(f"Error terminating {name}: {str(e)}")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info("Received shutdown signal")
        self.cleanup()
        sys.exit(0)
    
    def run(self) -> bool:
        """Run the complete startup sequence"""
        logger.info("Starting simple medical AI system...")
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            # Check prerequisites
            if not self.check_prerequisites():
                logger.error("Prerequisites check failed")
                return False
            
            # Install dependencies
            if not self.install_dependencies():
                logger.error("Dependencies installation failed")
                return False
            
            # Start Flask app
            if not self.start_flask_app():
                logger.error("Flask app startup failed")
                return False
            
            # Test connectivity
            if not self.test_connectivity():
                logger.error("Connectivity test failed")
                return False
            
            # Print summary
            self.print_summary()
            
            logger.info("System started successfully!")
            logger.info("Press Ctrl+C to stop the system")
            
            # Keep running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Shutdown requested")
                self.cleanup()
                return True
                
        except Exception as e:
            logger.error(f"Startup failed: {str(e)}")
            self.cleanup()
            return False

def main():
    """Main entry point"""
    startup = SimpleSystemStartup()
    
    if startup.run():
        logger.info("System shutdown completed successfully")
    else:
        logger.error("System startup failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 