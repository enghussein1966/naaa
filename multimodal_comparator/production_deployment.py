#!/usr/bin/env python3
"""
Production Deployment Script for Medical AI System
Ensures all services are properly connected and configured
"""

import os
import sys
import subprocess
import time
import requests
import json
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deployment.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class ProductionDeployment:
    """Production deployment manager"""
    
    def __init__(self):
        self.config = self._load_config()
        self.services_status = {}
        
    def _load_config(self) -> Dict[str, Any]:
        """Load deployment configuration"""
        return {
            'services': {
                'api_gateway': {'port': 8080, 'health_endpoint': '/api/health'},
                'flask_backend': {'port': 5000, 'health_endpoint': '/api/health'},
                'fastapi_clinical': {'port': 8000, 'health_endpoint': '/health'},
                'ml_models': {'port': 5001, 'health_endpoint': '/health'},
                'frontend': {'port': 3000, 'health_endpoint': '/health'},
                'postgres': {'port': 5432},
                'redis': {'port': 6379}
            },
            'docker_compose_file': 'docker-compose.yml',
            'environment_file': '.env',
            'ssl_certificates': {
                'cert_path': './ssl/cert.pem',
                'key_path': './ssl/key.pem'
            }
        }
        
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are met"""
        logger.info("🔍 Checking prerequisites...")
        
        prerequisites = [
            ('Docker', 'docker --version'),
            ('Docker Compose', 'docker-compose --version'),
            ('Python 3.8+', 'python --version'),
            ('Node.js 16+', 'node --version'),
            ('npm', 'npm --version')
        ]
        
        for name, command in prerequisites:
            try:
                result = subprocess.run(command.split(), capture_output=True, text=True)
                if result.returncode == 0:
                    logger.info(f"✅ {name}: {result.stdout.strip()}")
                else:
                    logger.error(f"❌ {name}: Not found or not working")
                    return False
            except Exception as e:
                logger.error(f"❌ {name}: {str(e)}")
                return False
                
        return True
        
    def setup_environment(self) -> bool:
        """Setup environment variables and configuration"""
        logger.info("⚙️ Setting up environment...")
        
        # Create .env file if it doesn't exist
        env_file = Path('.env')
        if not env_file.exists():
            env_content = """
# Database Configuration
DATABASE_URL=postgresql://postgres:password@postgres:5432/medical_ai
POSTGRES_DB=medical_ai
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# Redis Configuration
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=

# Security
SECRET_KEY=your-super-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production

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
            
        # Create necessary directories
        directories = ['logs', 'ssl', 'models', 'data']
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            
        # Create SSL certificates for HTTPS (self-signed for development)
        if not Path(self.config['ssl_certificates']['cert_path']).exists():
            self._generate_ssl_certificates()
            
        return True
        
    def _generate_ssl_certificates(self):
        """Generate self-signed SSL certificates"""
        logger.info("🔐 Generating SSL certificates...")
        
        cert_path = self.config['ssl_certificates']['cert_path']
        key_path = self.config['ssl_certificates']['key_path']
        
        # Create SSL directory
        Path('./ssl').mkdir(exist_ok=True)
        
        # Generate self-signed certificate
        cmd = [
            'openssl', 'req', '-x509', '-newkey', 'rsa:4096',
            '-keyout', key_path, '-out', cert_path,
            '-days', '365', '-nodes',
            '-subj', '/C=US/ST=State/L=City/O=MedicalAI/CN=localhost'
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info("✅ SSL certificates generated")
        except subprocess.CalledProcessError as e:
            logger.warning(f"⚠️ Could not generate SSL certificates: {e}")
            logger.info("Continuing without SSL certificates...")
            
    def build_services(self) -> bool:
        """Build all Docker services"""
        logger.info("🏗️ Building Docker services...")
        
        try:
            cmd = ['docker-compose', '-f', self.config['docker_compose_file'], 'build']
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            logger.info("✅ All services built successfully")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Build failed: {e.stderr}")
            return False
            
    def start_services(self) -> bool:
        """Start all services using Docker Compose"""
        logger.info("🚀 Starting services...")
        
        try:
            # Start services in background
            cmd = ['docker-compose', '-f', self.config['docker_compose_file'], 'up', '-d']
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            
            # Wait for services to be ready
            logger.info("⏳ Waiting for services to be ready...")
            time.sleep(30)
            
            # Check service health
            if self.check_all_services():
                logger.info("✅ All services started successfully")
                return True
            else:
                logger.error("❌ Some services failed to start properly")
                return False
                
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to start services: {e.stderr}")
            return False
            
    def check_all_services(self) -> bool:
        """Check health of all services"""
        logger.info("🔍 Checking service health...")
        
        all_healthy = True
        
        for service_name, service_config in self.config['services'].items():
            if 'health_endpoint' in service_config:
                healthy = self._check_service_health(service_name, service_config)
                self.services_status[service_name] = healthy
                if not healthy:
                    all_healthy = False
                    
        return all_healthy
        
    def _check_service_health(self, service_name: str, service_config: Dict) -> bool:
        """Check health of a specific service"""
        try:
            url = f"http://localhost:{service_config['port']}{service_config['health_endpoint']}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"✅ {service_name}: Healthy")
                return True
            else:
                logger.error(f"❌ {service_name}: Unhealthy (Status: {response.status_code})")
                return False
                
        except requests.RequestException as e:
            logger.error(f"❌ {service_name}: Connection failed - {str(e)}")
            return False
            
    def run_integration_tests(self) -> bool:
        """Run comprehensive integration tests"""
        logger.info("🧪 Running integration tests...")
        
        try:
            # Run the final integration test
            cmd = ['python', 'final_integration.py']
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            
            logger.info("✅ Integration tests passed")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Integration tests failed: {e.stderr}")
            return False
            
    def setup_monitoring(self) -> bool:
        """Setup monitoring and logging"""
        logger.info("📊 Setting up monitoring...")
        
        # Check if Prometheus and Grafana are accessible
        try:
            prometheus_response = requests.get('http://localhost:9090/-/healthy', timeout=5)
            grafana_response = requests.get('http://localhost:3001/api/health', timeout=5)
            
            if prometheus_response.status_code == 200:
                logger.info("✅ Prometheus is running")
            if grafana_response.status_code == 200:
                logger.info("✅ Grafana is running")
                
            return True
            
        except requests.RequestException as e:
            logger.warning(f"⚠️ Monitoring services not accessible: {str(e)}")
            return False
            
    def print_deployment_summary(self):
        """Print deployment summary"""
        logger.info("\n" + "="*60)
        logger.info("🎉 DEPLOYMENT SUMMARY")
        logger.info("="*60)
        
        logger.info("\n📋 Service Status:")
        for service_name, status in self.services_status.items():
            status_icon = "✅" if status else "❌"
            logger.info(f"  {status_icon} {service_name}")
            
        logger.info("\n🌐 Access URLs:")
        logger.info("  Frontend: http://localhost:3000")
        logger.info("  API Gateway: http://localhost:8080")
        logger.info("  Flask Backend: http://localhost:5000")
        logger.info("  FastAPI Clinical: http://localhost:8000")
        logger.info("  ML Models: http://localhost:5001")
        logger.info("  Prometheus: http://localhost:9090")
        logger.info("  Grafana: http://localhost:3001")
        
        logger.info("\n🔐 Default Credentials:")
        logger.info("  Admin: admin@medicalai.com / admin123")
        
        logger.info("\n📚 Documentation:")
        logger.info("  API Docs: http://localhost:8080/docs")
        logger.info("  Swagger UI: http://localhost:8000/docs")
        
        logger.info("\n🛠️ Management Commands:")
        logger.info("  View logs: docker-compose logs -f")
        logger.info("  Stop services: docker-compose down")
        logger.info("  Restart services: docker-compose restart")
        
        logger.info("="*60)
        
    def deploy(self) -> bool:
        """Run complete deployment process"""
        logger.info("🚀 Starting production deployment...")
        
        steps = [
            ("Checking prerequisites", self.check_prerequisites),
            ("Setting up environment", self.setup_environment),
            ("Building services", self.build_services),
            ("Starting services", self.start_services),
            ("Running integration tests", self.run_integration_tests),
            ("Setting up monitoring", self.setup_monitoring)
        ]
        
        for step_name, step_func in steps:
            logger.info(f"\n📋 {step_name}...")
            if not step_func():
                logger.error(f"❌ Deployment failed at: {step_name}")
                return False
                
        self.print_deployment_summary()
        logger.info("🎉 Deployment completed successfully!")
        return True

def main():
    """Main deployment function"""
    deployment = ProductionDeployment()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--check-only':
        # Only check prerequisites
        if deployment.check_prerequisites():
            logger.info("✅ All prerequisites are met")
        else:
            logger.error("❌ Prerequisites check failed")
            sys.exit(1)
    else:
        # Full deployment
        if deployment.deploy():
            sys.exit(0)
        else:
            sys.exit(1)

if __name__ == "__main__":
    main() 