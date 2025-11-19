#!/usr/bin/env python3
"""
Service Manager for Medical AI System
Starts and manages all services in the integrated system
"""

import subprocess
import time
import requests
import logging
import os
import signal
import sys
from typing import Dict, List

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ServiceManager:
    def __init__(self):
        self.services = {
            'flask_backend': {
                'port': 5000,
                'health_endpoint': '/api/health',
                'start_command': ['python', 'app.py'],
                'description': 'Flask Backend Service'
            },
            'fastapi_clinical': {
                'port': 8000,
                'health_endpoint': '/health',
                'start_command': ['uvicorn', 'app:app', '--host', '0.0.0.0', '--port', '8000'],
                'working_dir': './clinical_system',
                'description': 'FastAPI Clinical System'
            },
            'ml_models': {
                'port': 5001,
                'health_endpoint': '/health',
                'start_command': ['python', 'ml_models_service.py'],
                'description': 'ML Models Service'
            },
            'api_gateway': {
                'port': 8080,
                'health_endpoint': '/api/health',
                'start_command': ['python', 'api_gateway.py'],
                'description': 'API Gateway'
            },
            'frontend': {
                'port': 3000,
                'health_endpoint': '/health',
                'start_command': ['python', 'frontend_app.py'],
                'description': 'Python Frontend'
            }
        }
        self.processes: Dict[str, subprocess.Popen] = {}
        
    def check_service_health(self, service_name: str) -> bool:
        """Check if a service is healthy"""
        service = self.services[service_name]
        try:
            response = requests.get(
                f"http://localhost:{service['port']}{service['health_endpoint']}",
                timeout=5
            )
            return response.status_code == 200
        except requests.RequestException:
            return False
            
    def start_service(self, service_name: str) -> bool:
        """Start a specific service"""
        if service_name not in self.services:
            logger.error(f"Unknown service: {service_name}")
            return False
            
        service = self.services[service_name]
        logger.info(f"Starting {service['description']}...")
        
        try:
            # Set working directory if specified
            cwd = service.get('working_dir', '.')
            
            # Start the process
            process = subprocess.Popen(
                service['start_command'],
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.processes[service_name] = process
            
            # Wait a bit for the service to start
            time.sleep(3)
            
            # Check if service is healthy
            if self.check_service_health(service_name):
                logger.info(f"✅ {service['description']} started successfully")
                return True
            else:
                logger.error(f"❌ {service['description']} failed to start")
                return False
                
        except Exception as e:
            logger.error(f"Error starting {service_name}: {str(e)}")
            return False
            
    def stop_service(self, service_name: str):
        """Stop a specific service"""
        if service_name in self.processes:
            process = self.processes[service_name]
            logger.info(f"Stopping {service_name}...")
            
            try:
                process.terminate()
                process.wait(timeout=10)
                logger.info(f"✅ {service_name} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.warning(f"⚠️ {service_name} force killed")
                
            del self.processes[service_name]
            
    def start_all_services(self) -> bool:
        """Start all services in the correct order"""
        logger.info("🚀 Starting Medical AI System...")
        
        # Start services in dependency order
        service_order = ['flask_backend', 'fastapi_clinical', 'ml_models', 'api_gateway', 'frontend']
        
        for service_name in service_order:
            if not self.start_service(service_name):
                logger.error(f"Failed to start {service_name}. Stopping all services...")
                self.stop_all_services()
                return False
                
        logger.info("🎉 All services started successfully!")
        return True
        
    def stop_all_services(self):
        """Stop all running services"""
        logger.info("🛑 Stopping all services...")
        
        for service_name in list(self.processes.keys()):
            self.stop_service(service_name)
            
        logger.info("✅ All services stopped")
        
    def check_all_services(self) -> Dict[str, bool]:
        """Check health of all services"""
        status = {}
        for service_name in self.services:
            status[service_name] = self.check_service_health(service_name)
        return status
        
    def print_status(self):
        """Print status of all services"""
        logger.info("📊 Service Status:")
        status = self.check_all_services()
        
        for service_name, is_healthy in status.items():
            service = self.services[service_name]
            status_icon = "✅" if is_healthy else "❌"
            logger.info(f"  {status_icon} {service['description']} (Port {service['port']})")
            
    def run_interactive(self):
        """Run in interactive mode"""
        logger.info("🎮 Interactive Service Manager")
        logger.info("Commands: start, stop, status, health, quit")
        
        while True:
            try:
                command = input("\n> ").strip().lower()
                
                if command == 'start':
                    self.start_all_services()
                elif command == 'stop':
                    self.stop_all_services()
                elif command == 'status':
                    self.print_status()
                elif command == 'health':
                    status = self.check_all_services()
                    for service, healthy in status.items():
                        print(f"{service}: {'Healthy' if healthy else 'Unhealthy'}")
                elif command == 'quit':
                    self.stop_all_services()
                    break
                else:
                    logger.info("Unknown command. Use: start, stop, status, health, quit")
                    
            except KeyboardInterrupt:
                logger.info("\nReceived interrupt signal")
                self.stop_all_services()
                break
            except EOFError:
                break

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info("Received shutdown signal")
    if hasattr(signal_handler, 'service_manager'):
        signal_handler.service_manager.stop_all_services()
    sys.exit(0)

def main():
    """Main function"""
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create service manager
    manager = ServiceManager()
    signal_handler.service_manager = manager
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'start':
            success = manager.start_all_services()
            if success:
                logger.info("All services started. Press Ctrl+C to stop.")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    pass
            else:
                sys.exit(1)
        elif command == 'stop':
            manager.stop_all_services()
        elif command == 'status':
            manager.print_status()
        elif command == 'health':
            status = manager.check_all_services()
            for service, healthy in status.items():
                print(f"{service}: {'Healthy' if healthy else 'Unhealthy'}")
        elif command == 'interactive':
            manager.run_interactive()
        else:
            logger.error("Unknown command. Use: start, stop, status, health, interactive")
            sys.exit(1)
    else:
        # Default to interactive mode
        manager.run_interactive()

if __name__ == '__main__':
    main() 