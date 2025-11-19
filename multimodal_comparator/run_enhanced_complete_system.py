#!/usr/bin/env python3
"""
Enhanced Complete System Runner
تشغيل النظام الكامل المحسن مع جميع الميزات المتقدمة
"""

import os
import sys
import json
import logging
import asyncio
import threading
import time
import signal
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import warnings
warnings.filterwarnings('ignore')

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import enhanced system
from complete_enhanced_system_integration import CompleteEnhancedSystem, init_complete_enhanced_system

# Configure logging
def setup_logging():
    """Setup comprehensive logging"""
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/enhanced_system.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Create separate loggers for different components
    loggers = [
        'advanced_data_analytics_layer',
        'self_training_ai_system', 
        'model_monitoring_drift_detection',
        'explainable_ai_system',
        'complete_enhanced_system_integration'
    ]
    
    for logger_name in loggers:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.INFO)

class EnhancedSystemRunner:
    """Enhanced system runner with comprehensive features"""
    
    def __init__(self):
        self.system = None
        self.is_running = False
        self.startup_time = None
        self.processes = {}
        
        # Setup logging
        setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # System configuration
        self.config = self._load_config()
        
        self.logger.info("Enhanced System Runner initialized")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load system configuration"""
        config = {
            'system': {
                'name': 'Enhanced Medical AI System',
                'version': '2.0.0',
                'debug': False,
                'max_workers': 10
            },
            'components': {
                'analytics_dashboard': {
                    'enabled': True,
                    'host': '0.0.0.0',
                    'port': 8050
                },
                'monitoring': {
                    'enabled': True,
                    'prometheus_port': 9090,
                    'grafana_port': 3000
                },
                'self_training': {
                    'enabled': True,
                    'auto_retrain': True,
                    'retrain_interval': 3600  # 1 hour
                },
                'xai': {
                    'enabled': True,
                    'shap_enabled': True,
                    'lime_enabled': True
                }
            },
            'security': {
                'jwt_secret': os.getenv('JWT_SECRET', 'your-secret-key'),
                'encryption_enabled': True,
                'rate_limiting': True
            },
            'performance': {
                'max_concurrent_requests': 1000,
                'request_timeout': 30,
                'cache_enabled': True
            }
        }
        
        # Load from config file if exists
        config_path = 'config/enhanced_system_config.json'
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    file_config = json.load(f)
                    config.update(file_config)
                self.logger.info(f"Loaded configuration from {config_path}")
            except Exception as e:
                self.logger.warning(f"Could not load config file: {e}")
        
        return config
    
    def check_prerequisites(self) -> bool:
        """Check system prerequisites"""
        self.logger.info("Checking system prerequisites...")
        
        prerequisites = [
            ('Python 3.8+', 'python', '--version'),
            ('pip', 'python', '-m pip --version'),
            ('Node.js 16+', 'node', '--version'),
            ('npm', 'npm', '--version')
        ]
        
        missing_prerequisites = []
        
        for name, command, args in prerequisites:
            try:
                result = subprocess.run([command, args], capture_output=True, text=True)
                if result.returncode == 0:
                    self.logger.info(f"✓ {name}: {result.stdout.strip()}")
                else:
                    missing_prerequisites.append(name)
            except FileNotFoundError:
                missing_prerequisites.append(name)
        
        if missing_prerequisites:
            self.logger.error(f"Missing prerequisites: {missing_prerequisites}")
            return False
        
        self.logger.info("All prerequisites satisfied")
        return True
    
    def install_dependencies(self):
        """Install required dependencies"""
        self.logger.info("Installing dependencies...")
        
        try:
            # Install Python dependencies
            requirements_files = [
                'requirements_enhancements.txt',
                'requirements.txt'
            ]
            
            for req_file in requirements_files:
                if os.path.exists(req_file):
                    self.logger.info(f"Installing from {req_file}")
                    subprocess.run([
                        sys.executable, '-m', 'pip', 'install', '-r', req_file
                    ], check=True)
            
            # Install Node.js dependencies
            if os.path.exists('my-app/package.json'):
                self.logger.info("Installing Node.js dependencies")
                subprocess.run(['npm', 'install'], cwd='my-app', check=True)
            
            self.logger.info("Dependencies installed successfully")
            
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Error installing dependencies: {e}")
            raise
    
    def create_directories(self):
        """Create necessary directories"""
        directories = [
            'logs',
            'models',
            'data',
            'config',
            'reports',
            'backups',
            'temp'
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
        
        self.logger.info("Directories created successfully")
    
    async def initialize_system(self):
        """Initialize the enhanced system"""
        self.logger.info("Initializing enhanced system...")
        
        try:
            # Initialize the complete enhanced system
            self.system = init_complete_enhanced_system()
            
            # Start the system
            await self.system.start_complete_system()
            
            self.is_running = True
            self.startup_time = datetime.now()
            
            self.logger.info("Enhanced system initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing system: {e}")
            raise
    
    def start_frontend(self):
        """Start the React frontend"""
        if not os.path.exists('my-app'):
            self.logger.warning("Frontend directory not found")
            return
        
        try:
            self.logger.info("Starting React frontend...")
            
            # Start React development server
            frontend_process = subprocess.Popen(
                ['npm', 'start'],
                cwd='my-app',
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.processes['frontend'] = frontend_process
            self.logger.info("Frontend started successfully")
            
        except Exception as e:
            self.logger.error(f"Error starting frontend: {e}")
    
    def start_backend_services(self):
        """Start backend services"""
        self.logger.info("Starting backend services...")
        
        try:
            # Start main Flask application
            backend_process = subprocess.Popen([
                sys.executable, 'app.py'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            self.processes['backend'] = backend_process
            
            # Start additional services if needed
            services = [
                ('clinical_system', 'clinical_system/app.py'),
                ('api_gateway', 'api_gateway/gateway.py')
            ]
            
            for service_name, service_path in services:
                if os.path.exists(service_path):
                    try:
                        process = subprocess.Popen([
                            sys.executable, service_path
                        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                        self.processes[service_name] = process
                        self.logger.info(f"Started {service_name}")
                    except Exception as e:
                        self.logger.warning(f"Could not start {service_name}: {e}")
            
            self.logger.info("Backend services started successfully")
            
        except Exception as e:
            self.logger.error(f"Error starting backend services: {e}")
    
    async def run_system_health_check(self):
        """Run comprehensive system health check"""
        self.logger.info("Running system health check...")
        
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'healthy',
            'components': {},
            'issues': []
        }
        
        # Check system status
        if self.system:
            try:
                system_status = self.system.get_system_status()
                health_status['components']['enhanced_system'] = system_status
            except Exception as e:
                health_status['components']['enhanced_system'] = {'status': 'error', 'error': str(e)}
                health_status['issues'].append(f"Enhanced system error: {e}")
        
        # Check process status
        for process_name, process in self.processes.items():
            if process.poll() is None:
                health_status['components'][process_name] = {'status': 'running'}
            else:
                health_status['components'][process_name] = {'status': 'stopped'}
                health_status['issues'].append(f"{process_name} process stopped")
        
        # Check system resources
        try:
            import psutil
            cpu_percent = psutil.cpu_percent()
            memory_percent = psutil.virtual_memory().percent
            disk_percent = psutil.disk_usage('/').percent
            
            health_status['resources'] = {
                'cpu_percent': cpu_percent,
                'memory_percent': memory_percent,
                'disk_percent': disk_percent
            }
            
            if cpu_percent > 90 or memory_percent > 90 or disk_percent > 90:
                health_status['overall_status'] = 'warning'
                health_status['issues'].append("High resource usage detected")
                
        except ImportError:
            self.logger.warning("psutil not available for resource monitoring")
        
        # Log health status
        if health_status['issues']:
            self.logger.warning(f"Health check issues: {health_status['issues']}")
        else:
            self.logger.info("System health check passed")
        
        # Save health report
        with open('reports/health_check.json', 'w') as f:
            json.dump(health_status, f, indent=2, default=str)
        
        return health_status
    
    async def run_performance_test(self):
        """Run performance tests"""
        self.logger.info("Running performance tests...")
        
        performance_results = {
            'timestamp': datetime.now().isoformat(),
            'tests': {}
        }
        
        # Test prediction performance
        if self.system:
            try:
                test_data = {
                    'patient_id': 'test_001',
                    'age': 45,
                    'gender': 'male',
                    'glucose': 140,
                    'bmi': 28.5,
                    'blood_pressure': 135,
                    'smoking': True,
                    'family_history': True
                }
                
                start_time = time.time()
                result = await self.system.process_medical_prediction(test_data)
                end_time = time.time()
                
                performance_results['tests']['prediction'] = {
                    'response_time': end_time - start_time,
                    'success': 'error' not in result,
                    'result': result
                }
                
            except Exception as e:
                performance_results['tests']['prediction'] = {
                    'error': str(e)
                }
        
        # Save performance results
        with open('reports/performance_test.json', 'w') as f:
            json.dump(performance_results, f, indent=2, default=str)
        
        self.logger.info("Performance tests completed")
        return performance_results
    
    def generate_system_report(self):
        """Generate comprehensive system report"""
        self.logger.info("Generating system report...")
        
        report = {
            'system_info': {
                'name': self.config['system']['name'],
                'version': self.config['system']['version'],
                'startup_time': self.startup_time.isoformat() if self.startup_time else None,
                'uptime': str(datetime.now() - self.startup_time) if self.startup_time else None
            },
            'configuration': self.config,
            'components': {
                'enhanced_system': 'Running' if self.is_running else 'Stopped',
                'frontend': 'Running' if 'frontend' in self.processes else 'Stopped',
                'backend': 'Running' if 'backend' in self.processes else 'Stopped'
            },
            'capabilities': [
                'Advanced Medical AI Predictions',
                'Real-time Data Analytics',
                'Self-Training AI Models',
                'Model Monitoring & Drift Detection',
                'Explainable AI (XAI)',
                'Multi-language Support',
                'Comprehensive Security',
                'High Performance & Scalability'
            ],
            'endpoints': {
                'main_app': 'http://localhost:5000',
                'analytics_dashboard': 'http://localhost:8050',
                'frontend': 'http://localhost:3000',
                'api_docs': 'http://localhost:5000/api/docs'
            }
        }
        
        # Save report
        with open('reports/system_report.json', 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        self.logger.info("System report generated successfully")
        return report
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down gracefully...")
            self.shutdown()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def shutdown(self):
        """Graceful system shutdown"""
        self.logger.info("Shutting down enhanced system...")
        
        # Stop all processes
        for process_name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                self.logger.info(f"Stopped {process_name}")
            except subprocess.TimeoutExpired:
                process.kill()
                self.logger.warning(f"Force killed {process_name}")
            except Exception as e:
                self.logger.error(f"Error stopping {process_name}: {e}")
        
        # Generate final report
        self.generate_system_report()
        
        self.logger.info("Enhanced system shutdown completed")
        sys.exit(0)
    
    async def run(self):
        """Run the complete enhanced system"""
        self.logger.info("Starting Enhanced Medical AI System...")
        
        try:
            # Check prerequisites
            if not self.check_prerequisites():
                self.logger.error("Prerequisites check failed")
                return
            
            # Install dependencies
            self.install_dependencies()
            
            # Create directories
            self.create_directories()
            
            # Setup signal handlers
            self.setup_signal_handlers()
            
            # Initialize system
            await self.initialize_system()
            
            # Start frontend
            self.start_frontend()
            
            # Start backend services
            self.start_backend_services()
            
            # Wait for services to start
            await asyncio.sleep(5)
            
            # Run health check
            await self.run_system_health_check()
            
            # Run performance test
            await self.run_performance_test()
            
            # Generate initial report
            self.generate_system_report()
            
            self.logger.info("Enhanced system started successfully!")
            self.logger.info("Access the system at:")
            self.logger.info("  - Main Application: http://localhost:5000")
            self.logger.info("  - Analytics Dashboard: http://localhost:8050")
            self.logger.info("  - Frontend: http://localhost:3000")
            
            # Keep system running
            while self.is_running:
                try:
                    # Run periodic health checks
                    await asyncio.sleep(300)  # Every 5 minutes
                    await self.run_system_health_check()
                    
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}")
                    await asyncio.sleep(60)
            
        except Exception as e:
            self.logger.error(f"Error running enhanced system: {e}")
            raise
        finally:
            self.shutdown()

def main():
    """Main entry point"""
    runner = EnhancedSystemRunner()
    
    try:
        asyncio.run(runner.run())
    except KeyboardInterrupt:
        runner.logger.info("Received keyboard interrupt")
    except Exception as e:
        runner.logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 