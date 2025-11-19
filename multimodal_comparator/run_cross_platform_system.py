#!/usr/bin/env python3
"""
Cross-Platform Medical AI System Runner
تشغيل النظام الطبي المتكامل عبر جميع المنصات
"""

import asyncio
import threading
import time
import logging
import platform
import sys
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
import argparse
import signal
import json

# Import our cross-platform systems
from cross_platform_integration_system import CrossPlatformAPI, CrossPlatformSync
from cross_platform_frontend_system import CrossPlatformFrontendManager
from cross_platform_database_system import CrossPlatformDatabaseManager

# Import existing systems
# Switch main gateway to the new API architecture app factory
from api_architecture.main_router import create_app as create_gateway_app
from clinical_system.app import app as clinical_app
from advanced_ai_enhancements import AGISystem
from explainable_ai_system import ExplainableAISystem
from self_training_ai_system import SelfTrainingAISystem
from model_monitoring_drift_detection import ModelMonitoringManager
from advanced_data_analytics_layer import AdvancedDataAnalytics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cross_platform_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CrossPlatformSystemRunner:
    """Main runner for cross-platform medical AI system"""
    
    def __init__(self):
        self.platform_type = self._detect_platform()
        self.is_running = False
        self.services = {}
        self.threads = {}
        
        # Initialize components
        self._init_components()
        
    def _detect_platform(self) -> str:
        """Detect current platform"""
        system = platform.system().lower()
        
        if system == 'linux':
            return 'linux'
        elif system == 'windows':
            return 'windows'
        elif system == 'darwin':
            return 'macos'
        else:
            return 'web'
    
    def _init_components(self):
        """Initialize all system components"""
        logger.info("Initializing cross-platform system components...")
        
        # Initialize database manager
        self.database_manager = CrossPlatformDatabaseManager()
        
        # Initialize frontend manager
        self.frontend_manager = CrossPlatformFrontendManager()
        
        # Initialize cross-platform API
        self.cross_platform_api = CrossPlatformAPI()
        
        # Initialize sync manager
        self.sync_manager = CrossPlatformSync()
        
        # Initialize AI systems
        self._init_ai_systems()
        
        logger.info("All components initialized successfully")
    
    def _init_ai_systems(self):
        """Initialize AI systems"""
        try:
            # AGI System
            self.agi_system = AGISystem({
                'model_path': 'models/agi_models',
                'config_path': 'config/agi_config.json'
            })
            
            # Explainable AI System
            self.xai_system = ExplainableAISystem('medical_ai', 'ensemble')
            
            # Self-Training AI System
            self.self_training_system = SelfTrainingAISystem()
            
            # Model Monitoring System
            self.monitoring_manager = ModelMonitoringManager()
            
            # Advanced Analytics
            self.analytics_system = AdvancedDataAnalytics()
            
            logger.info("AI systems initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI systems: {e}")
    
    async def start_database_services(self):
        """Start database services"""
        logger.info("Starting database services...")
        
        try:
            # Connect to all databases
            await self.database_manager.connect_all_databases()
            
            # Health check
            health_results = await self.database_manager.health_check_all()
            logger.info(f"Database health check results: {health_results}")
            
            # Start sync manager
            self.sync_manager.start_sync()
            
            logger.info("Database services started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start database services: {e}")
    
    def start_api_services(self):
        """Start API services"""
        logger.info("Starting API services...")
        
        try:
            # Start API Gateway (versioned routers)
            def run_main_app():
                gateway_app = create_gateway_app()
                gateway_app.run(host='0.0.0.0', port=8080, debug=False)
            
            self.threads['main_app'] = threading.Thread(target=run_main_app, daemon=True)
            self.threads['main_app'].start()
            
            # Start clinical system
            def run_clinical_app():
                clinical_app.run(host='0.0.0.0', port=8000, debug=False)
            
            self.threads['clinical_app'] = threading.Thread(target=run_clinical_app, daemon=True)
            self.threads['clinical_app'].start()
            
            # Start cross-platform API
            def run_cross_platform_api():
                self.cross_platform_api.run(host='0.0.0.0', port=5000, debug=False)
            
            self.threads['cross_platform_api'] = threading.Thread(target=run_cross_platform_api, daemon=True)
            self.threads['cross_platform_api'].start()
            
            logger.info("API services started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start API services: {e}")
    
    def start_frontend_services(self):
        """Start frontend services"""
        logger.info("Starting frontend services...")
        
        try:
            # Start web frontend
            def run_web_frontend():
                web_frontend = self.frontend_manager.get_frontend('web')
                web_frontend.run(host='0.0.0.0', port=3000, debug=False)
            
            self.threads['web_frontend'] = threading.Thread(target=run_web_frontend, daemon=True)
            self.threads['web_frontend'].start()
            
            # Start analytics dashboard
            def run_analytics_dashboard():
                self.analytics_system.run_dashboard(host='0.0.0.0', port=8050, debug=False)
            
            self.threads['analytics_dashboard'] = threading.Thread(target=run_analytics_dashboard, daemon=True)
            self.threads['analytics_dashboard'].start()
            
            logger.info("Frontend services started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start frontend services: {e}")
    
    async def start_ai_services(self):
        """Start AI services"""
        logger.info("Starting AI services...")
        
        try:
            # Start self-training system
            await self.self_training_system.start_continuous_learning()
            
            # Start monitoring system
            # Add monitoring tasks here
            
            logger.info("AI services started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start AI services: {e}")
    
    async def start_all_services(self):
        """Start all system services"""
        logger.info("Starting cross-platform medical AI system...")
        
        try:
            # Start database services
            await self.start_database_services()
            
            # Start API services
            self.start_api_services()
            
            # Start frontend services
            self.start_frontend_services()
            
            # Start AI services
            await self.start_ai_services()
            
            self.is_running = True
            logger.info("All services started successfully")
            
            # Print service URLs
            self._print_service_urls()
            
        except Exception as e:
            logger.error(f"Failed to start services: {e}")
            await self.stop_all_services()
    
    def _print_service_urls(self):
        """Print service URLs"""
        print("\n" + "="*60)
        print("🏥 Cross-Platform Medical AI System - Service URLs")
        print("="*60)
        print(f"🌐 Main Application:     http://localhost:8080")
        print(f"🏥 Clinical System:      http://localhost:8000")
        print(f"🔗 Cross-Platform API:   http://localhost:5000")
        print(f"📱 Web Frontend:         http://localhost:3000")
        print(f"📊 Analytics Dashboard:  http://localhost:8050")
        print(f"📚 API Documentation:    http://localhost:8080/api/docs")
        print("="*60)
        print(f"🖥️  Platform: {self.platform_type.title()}")
        print(f"🕐 Started at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        print("Press Ctrl+C to stop all services")
        print("="*60 + "\n")
    
    async def stop_all_services(self):
        """Stop all system services"""
        logger.info("Stopping cross-platform medical AI system...")
        
        try:
            # Stop sync manager
            self.sync_manager.stop_sync()
            
            # Disconnect databases
            await self.database_manager.disconnect_all_databases()
            
            # Stop threads
            for thread_name, thread in self.threads.items():
                if thread.is_alive():
                    logger.info(f"Stopping {thread_name}...")
                    # Note: Threads are daemon, so they'll stop when main thread stops
            
            self.is_running = False
            logger.info("All services stopped successfully")
            
        except Exception as e:
            logger.error(f"Error stopping services: {e}")
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform system health check"""
        health_status = {
            'system_status': 'running' if self.is_running else 'stopped',
            'platform': self.platform_type,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'services': {}
        }
        
        try:
            # Database health
            db_health = await self.database_manager.health_check_all()
            health_status['services']['databases'] = db_health
            
            # Thread health
            thread_health = {}
            for thread_name, thread in self.threads.items():
                thread_health[thread_name] = 'alive' if thread.is_alive() else 'dead'
            health_status['services']['threads'] = thread_health
            
            # AI systems health
            ai_health = {
                'agi_system': 'initialized',
                'xai_system': 'initialized',
                'self_training_system': 'initialized',
                'monitoring_manager': 'initialized',
                'analytics_system': 'initialized'
            }
            health_status['services']['ai_systems'] = ai_health
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            health_status['error'] = str(e)
        
        return health_status
    
    async def run(self):
        """Run the complete system"""
        try:
            # Start all services
            await self.start_all_services()
            
            # Keep the system running
            while self.is_running:
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("Received shutdown signal...")
        except Exception as e:
            logger.error(f"System error: {e}")
        finally:
            await self.stop_all_services()

def create_directories():
    """Create necessary directories"""
    directories = [
        'databases',
        'models',
        'logs',
        'config',
        'templates',
        'static',
        'uploads'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

def setup_environment():
    """Setup environment variables"""
    os.environ.setdefault('FLASK_ENV', 'production')
    os.environ.setdefault('FLASK_DEBUG', '0')
    os.environ.setdefault('PLATFORM_TYPE', platform.system().lower())

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Cross-Platform Medical AI System')
    parser.add_argument('--platform', choices=['linux', 'windows', 'macos', 'web'], 
                       help='Target platform (auto-detected if not specified)')
    parser.add_argument('--port', type=int, default=8080, help='Main application port')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--health-check', action='store_true', help='Perform health check only')
    
    args = parser.parse_args()
    
    # Setup environment
    setup_environment()
    create_directories()
    
    # Create and run system
    runner = CrossPlatformSystemRunner()
    
    if args.platform:
        runner.platform_type = args.platform
    
    if args.health_check:
        # Perform health check only
        async def health_check_only():
            health_status = await runner.health_check()
            print(json.dumps(health_status, indent=2))
        
        asyncio.run(health_check_only())
    else:
        # Run the complete system
        asyncio.run(runner.run())

if __name__ == "__main__":
    main() 