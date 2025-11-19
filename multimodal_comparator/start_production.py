#!/usr/bin/env python3
"""
Production Startup Script for Medical AI System
Ensures all services are properly connected and ready for production
"""

import os
import sys
import subprocess
import time
import requests
import json
import logging
import signal
from typing import Dict, List, Any, Optional
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('production.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class ProductionStartup:
    """Production startup manager"""
    
    def __init__(self):
        self.processes = {}
        self.services_ready = {}
        self.startup_order = [
            'database',
            'redis', 
            'ml_models',
            'flask_backend',
            'fastapi_clinical',
            'api_gateway',
            'frontend'
        ]
        
    def check_dependencies(self) -> bool:
        """Check if all required dependencies are installed"""
        logger.info("🔍 Checking dependencies...")
        
        dependencies = [
            ('Python 3.8+', 'python', '--version'),
            ('pip', 'pip', '--version'),
            ('Docker', 'docker', '--version'),
            ('Docker Compose', 'docker-compose', '--version'),
            ('Node.js', 'node', '--version'),
            ('npm', 'npm', '--version')
        ]
        
        for name, command, arg in dependencies:
            try:
                result = subprocess.run([command, arg], capture_output=True, text=True)
                if result.returncode == 0:
                    logger.info(f"✅ {name}: {result.stdout.strip()}")
                else:
                    logger.error(f"❌ {name}: Not found")
                    return False
            except Exception as e:
                logger.error(f"❌ {name}: {str(e)}")
                return False
                
        return True
        
    def setup_environment(self) -> bool:
        """Setup environment and configuration"""
        logger.info("⚙️ Setting up environment...")
        
        # Create necessary directories
        directories = ['logs', 'data', 'models', 'ssl', 'temp']
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            
        # Create .env file if it doesn't exist
        env_file = Path('.env')
        if not env_file.exists():
            env_content = """
# Production Environment Configuration
NODE_ENV=production
FLASK_ENV=production

# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/medical_ai
POSTGRES_DB=medical_ai
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# Security
SECRET_KEY=your-super-secret-production-key-change-this
JWT_SECRET_KEY=your-jwt-secret-production-key-change-this

# API Configuration
API_BASE_URL=http://localhost:8080/api
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]

# ML Models Configuration
ML_MODELS_PATH=./models
DEFAULT_MODEL=logistic_regression

# Monitoring
PROMETHEUS_ENABLED=true
GRAFANA_PASSWORD=admin

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/medical_ai.log
"""
            env_file.write_text(env_content.strip())
            logger.info("✅ Created .env file")
            
        return True
        
    def start_database(self) -> bool:
        """Start PostgreSQL database"""
        logger.info("🗄️ Starting PostgreSQL database...")
        
        try:
            # Check if PostgreSQL is already running
            result = subprocess.run(['pg_isready', '-h', 'localhost', '-p', '5432'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("✅ PostgreSQL is already running")
                return True
                
            # Start PostgreSQL using Docker
            cmd = [
                'docker', 'run', '-d',
                '--name', 'medical_ai_postgres',
                '-e', 'POSTGRES_DB=medical_ai',
                '-e', 'POSTGRES_USER=postgres',
                '-e', 'POSTGRES_PASSWORD=password',
                '-p', '5432:5432',
                '-v', 'postgres_data:/var/lib/postgresql/data',
                'postgres:15'
            ]
            
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            
            # Wait for database to be ready
            logger.info("⏳ Waiting for database to be ready...")
            for i in range(30):
                time.sleep(2)
                result = subprocess.run(['pg_isready', '-h', 'localhost', '-p', '5432'], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    logger.info("✅ PostgreSQL started successfully")
                    return True
                    
            logger.error("❌ PostgreSQL failed to start")
            return False
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to start PostgreSQL: {e}")
            return False
            
    def start_redis(self) -> bool:
        """Start Redis cache"""
        logger.info("🔴 Starting Redis cache...")
        
        try:
            # Check if Redis is already running
            result = subprocess.run(['redis-cli', 'ping'], capture_output=True, text=True)
            
            if result.returncode == 0 and 'PONG' in result.stdout:
                logger.info("✅ Redis is already running")
                return True
                
            # Start Redis using Docker
            cmd = [
                'docker', 'run', '-d',
                '--name', 'medical_ai_redis',
                '-p', '6379:6379',
                'redis:7-alpine'
            ]
            
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            
            # Wait for Redis to be ready
            logger.info("⏳ Waiting for Redis to be ready...")
            for i in range(15):
                time.sleep(2)
                result = subprocess.run(['redis-cli', 'ping'], capture_output=True, text=True)
                if result.returncode == 0 and 'PONG' in result.stdout:
                    logger.info("✅ Redis started successfully")
                    return True
                    
            logger.error("❌ Redis failed to start")
            return False
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to start Redis: {e}")
            return False
            
    def start_ml_models_service(self) -> bool:
        """Start ML Models service"""
        logger.info("🤖 Starting ML Models service...")
        
        try:
            cmd = ['python', 'ml_models_service.py']
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.processes['ml_models'] = process
            
            # Wait for service to be ready
            logger.info("⏳ Waiting for ML Models service...")
            for i in range(30):
                time.sleep(2)
                try:
                    response = requests.get('http://localhost:5001/health', timeout=5)
                    if response.status_code == 200:
                        logger.info("✅ ML Models service started successfully")
                        return True
                except requests.RequestException:
                    continue
                    
            logger.error("❌ ML Models service failed to start")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to start ML Models service: {e}")
            return False
            
    def start_flask_backend(self) -> bool:
        """Start Flask backend service"""
        logger.info("🐍 Starting Flask backend...")
        
        try:
            cmd = ['python', 'app.py']
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.processes['flask_backend'] = process
            
            # Wait for service to be ready
            logger.info("⏳ Waiting for Flask backend...")
            for i in range(30):
                time.sleep(2)
                try:
                    response = requests.get('http://localhost:5000/api/health', timeout=5)
                    if response.status_code == 200:
                        logger.info("✅ Flask backend started successfully")
                        return True
                except requests.RequestException:
                    continue
                    
            logger.error("❌ Flask backend failed to start")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to start Flask backend: {e}")
            return False
            
    def start_fastapi_clinical(self) -> bool:
        """Start FastAPI clinical system"""
        logger.info("⚡ Starting FastAPI clinical system...")
        
        try:
            # Change to clinical_system directory
            original_dir = os.getcwd()
            os.chdir('clinical_system')
            
            cmd = ['uvicorn', 'app:app', '--host', '0.0.0.0', '--port', '8000']
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.processes['fastapi_clinical'] = process
            
            # Change back to original directory
            os.chdir(original_dir)
            
            # Wait for service to be ready
            logger.info("⏳ Waiting for FastAPI clinical system...")
            for i in range(30):
                time.sleep(2)
                try:
                    response = requests.get('http://localhost:8000/health', timeout=5)
                    if response.status_code == 200:
                        logger.info("✅ FastAPI clinical system started successfully")
                        return True
                except requests.RequestException:
                    continue
                    
            logger.error("❌ FastAPI clinical system failed to start")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to start FastAPI clinical system: {e}")
            return False
            
    def start_api_gateway(self) -> bool:
        """Start API Gateway"""
        logger.info("🚪 Starting API Gateway...")
        
        try:
            cmd = ['python', 'api_gateway.py']
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.processes['api_gateway'] = process
            
            # Wait for service to be ready
            logger.info("⏳ Waiting for API Gateway...")
            for i in range(30):
                time.sleep(2)
                try:
                    response = requests.get('http://localhost:8080/api/health', timeout=5)
                    if response.status_code == 200:
                        logger.info("✅ API Gateway started successfully")
                        return True
                except requests.RequestException:
                    continue
                    
            logger.error("❌ API Gateway failed to start")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to start API Gateway: {e}")
            return False
            
    def start_frontend(self) -> bool:
        """Start frontend application"""
        logger.info("🌐 Starting frontend application...")
        
        try:
            # Change to my-app directory
            original_dir = os.getcwd()
            os.chdir('my-app')
            
            # Install dependencies if needed
            if not Path('node_modules').exists():
                logger.info("📦 Installing frontend dependencies...")
                subprocess.run(['npm', 'install'], check=True, capture_output=True, text=True)
                
            # Start development server
            cmd = ['npm', 'run', 'dev']
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.processes['frontend'] = process
            
            # Change back to original directory
            os.chdir(original_dir)
            
            # Wait for service to be ready
            logger.info("⏳ Waiting for frontend application...")
            for i in range(30):
                time.sleep(2)
                try:
                    response = requests.get('http://localhost:5173', timeout=5)
                    if response.status_code == 200:
                        logger.info("✅ Frontend application started successfully")
                        return True
                except requests.RequestException:
                    continue
                    
            logger.error("❌ Frontend application failed to start")
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to start frontend application: {e}")
            return False
            
    def start_all_services(self) -> bool:
        """Start all services in the correct order"""
        logger.info("🚀 Starting all services...")
        
        startup_functions = {
            'database': self.start_database,
            'redis': self.start_redis,
            'ml_models': self.start_ml_models_service,
            'flask_backend': self.start_flask_backend,
            'fastapi_clinical': self.start_fastapi_clinical,
            'api_gateway': self.start_api_gateway,
            'frontend': self.start_frontend
        }
        
        for service_name in self.startup_order:
            logger.info(f"\n📋 Starting {service_name}...")
            
            if service_name in startup_functions:
                if startup_functions[service_name]():
                    self.services_ready[service_name] = True
                else:
                    self.services_ready[service_name] = False
                    logger.error(f"❌ Failed to start {service_name}")
                    return False
            else:
                logger.warning(f"⚠️ No startup function for {service_name}")
                
        return True
        
    def run_connectivity_check(self) -> bool:
        """Run connectivity check"""
        logger.info("🔍 Running connectivity check...")
        
        try:
            from service_connectivity import ServiceConnectivityChecker
            checker = ServiceConnectivityChecker()
            results = checker.run_comprehensive_check()
            
            # Check if all critical services are healthy
            health_percentage = results['overall_health']['health_percentage']
            
            if health_percentage >= 80:
                logger.info(f"✅ Connectivity check passed: {health_percentage:.1f}% healthy")
                return True
            else:
                logger.error(f"❌ Connectivity check failed: {health_percentage:.1f}% healthy")
                return False
                
        except Exception as e:
            logger.error(f"❌ Connectivity check failed: {e}")
            return False
            
    def print_startup_summary(self):
        """Print startup summary"""
        logger.info("\n" + "="*60)
        logger.info("🎉 PRODUCTION STARTUP SUMMARY")
        logger.info("="*60)
        
        logger.info("\n📋 Service Status:")
        for service_name, ready in self.services_ready.items():
            status_icon = "✅" if ready else "❌"
            logger.info(f"  {status_icon} {service_name}")
            
        logger.info("\n🌐 Access URLs:")
        logger.info("  Frontend: http://localhost:5173")
        logger.info("  API Gateway: http://localhost:8080")
        logger.info("  Flask Backend: http://localhost:5000")
        logger.info("  FastAPI Clinical: http://localhost:8000")
        logger.info("  ML Models: http://localhost:5001")
        
        logger.info("\n🔐 Default Credentials:")
        logger.info("  Admin: admin@medicalai.com / admin123")
        
        logger.info("\n📚 Documentation:")
        logger.info("  API Docs: http://localhost:8080/docs")
        logger.info("  Swagger UI: http://localhost:8000/docs")
        
        logger.info("\n🛠️ Management Commands:")
        logger.info("  Stop all services: Ctrl+C")
        logger.info("  View logs: tail -f production.log")
        
        logger.info("="*60)
        
    def cleanup(self):
        """Cleanup processes on shutdown"""
        logger.info("\n🛑 Shutting down services...")
        
        for service_name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=10)
                logger.info(f"✅ {service_name} stopped")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.warning(f"⚠️ {service_name} force killed")
            except Exception as e:
                logger.error(f"❌ Error stopping {service_name}: {e}")
                
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"\n📡 Received signal {signum}, shutting down...")
        self.cleanup()
        sys.exit(0)
        
    def run(self) -> bool:
        """Run complete startup process"""
        logger.info("🚀 Starting production deployment...")
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            steps = [
                ("Checking dependencies", self.check_dependencies),
                ("Setting up environment", self.setup_environment),
                ("Starting all services", self.start_all_services),
                ("Running connectivity check", self.run_connectivity_check)
            ]
            
            for step_name, step_func in steps:
                logger.info(f"\n📋 {step_name}...")
                if not step_func():
                    logger.error(f"❌ Startup failed at: {step_name}")
                    return False
                    
            self.print_startup_summary()
            logger.info("🎉 Production startup completed successfully!")
            
            # Keep the script running
            logger.info("\n🔄 Services are running. Press Ctrl+C to stop.")
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("\n📡 Shutdown requested by user")
            self.cleanup()
            return True
        except Exception as e:
            logger.error(f"❌ Startup failed: {e}")
            self.cleanup()
            return False

def main():
    """Main function"""
    startup = ProductionStartup()
    
    if startup.run():
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main() 