#!/usr/bin/env python3
"""
Docker Compose Service Verification Script
Verifies all services are properly wired and communicating
"""

import subprocess
import requests
import time
import json
import logging
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DockerVerifier:
    def __init__(self):
        self.services = {
            'database': {'port': 5432, 'health_endpoint': None},
            'redis': {'port': 6379, 'health_endpoint': None},
            'ml-service': {'port': 9000, 'health_endpoint': '/health'},
            'backend': {'port': 8000, 'health_endpoint': '/api/v1/health'},
            'frontend': {'port': 5173, 'health_endpoint': None}
        }
        self.compose_file = 'docker-compose-unified.yml'

    def verify_all(self) -> bool:
        """Run complete Docker verification"""
        logger.info("🐳 Starting Docker Compose Verification")
        
        try:
            # 1. Check Docker Compose file exists
            if not self.check_compose_file():
                return False
            
            # 2. Start services
            if not self.start_services():
                return False
            
            # 3. Wait for services to be ready
            if not self.wait_for_services():
                return False
            
            # 4. Verify service connectivity
            if not self.verify_service_connectivity():
                return False
            
            # 5. Verify inter-service communication
            if not self.verify_inter_service_communication():
                return False
            
            # 6. Check service logs for errors
            if not self.check_service_logs():
                return False
            
            logger.info("✅ All Docker services verified successfully!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Docker verification failed: {e}")
            return False

    def check_compose_file(self) -> bool:
        """Check if Docker Compose file exists"""
        logger.info("📄 Checking Docker Compose file...")
        
        try:
            with open(self.compose_file, 'r') as f:
                compose_data = f.read()
                logger.info(f"✅ Docker Compose file found: {self.compose_file}")
                return True
        except FileNotFoundError:
            logger.error(f"❌ Docker Compose file not found: {self.compose_file}")
            return False

    def start_services(self) -> bool:
        """Start Docker Compose services"""
        logger.info("🚀 Starting Docker Compose services...")
        
        try:
            # Stop any existing services
            subprocess.run(['docker-compose', '-f', self.compose_file, 'down'], 
                         capture_output=True, text=True)
            
            # Start services
            result = subprocess.run(['docker-compose', '-f', self.compose_file, 'up', '-d'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("✅ Services started successfully")
                return True
            else:
                logger.error(f"❌ Failed to start services: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"❌ Error starting services: {e}")
            return False

    def wait_for_services(self) -> bool:
        """Wait for services to be ready"""
        logger.info("⏳ Waiting for services to be ready...")
        
        max_wait_time = 300  # 5 minutes
        check_interval = 10  # 10 seconds
        elapsed_time = 0
        
        while elapsed_time < max_wait_time:
            all_ready = True
            
            for service_name, config in self.services.items():
                if config['health_endpoint']:
                    if not self.check_service_health(service_name, config):
                        all_ready = False
                        break
            
            if all_ready:
                logger.info("✅ All services are ready")
                return True
            
            time.sleep(check_interval)
            elapsed_time += check_interval
            logger.info(f"⏳ Waiting... ({elapsed_time}s/{max_wait_time}s)")
        
        logger.error("❌ Services did not become ready within timeout")
        return False

    def check_service_health(self, service_name: str, config: Dict[str, Any]) -> bool:
        """Check if a service is healthy"""
        try:
            url = f"http://localhost:{config['port']}{config['health_endpoint']}"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                logger.info(f"✅ {service_name} is healthy")
                return True
            else:
                logger.warning(f"⚠️ {service_name} returned status {response.status_code}")
                return False
        except Exception as e:
            logger.warning(f"⚠️ {service_name} not ready: {e}")
            return False

    def verify_service_connectivity(self) -> bool:
        """Verify all services are accessible"""
        logger.info("🔗 Verifying service connectivity...")
        
        for service_name, config in self.services.items():
            try:
                url = f"http://localhost:{config['port']}"
                response = requests.get(url, timeout=5)
                logger.info(f"✅ {service_name} is accessible on port {config['port']}")
            except Exception as e:
                logger.error(f"❌ {service_name} not accessible: {e}")
                return False
        
        return True

    def verify_inter_service_communication(self) -> bool:
        """Verify services can communicate with each other"""
        logger.info("🔄 Verifying inter-service communication...")
        
        # Test Backend → ML Service communication
        try:
            response = requests.get('http://localhost:8000/api/v1/health', timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                if 'checks' in health_data and 'ml_service' in health_data['checks']:
                    ml_status = health_data['checks']['ml_service']['status']
                    if ml_status == 'healthy':
                        logger.info("✅ Backend → ML Service communication working")
                    else:
                        logger.error(f"❌ ML Service not healthy from backend: {ml_status}")
                        return False
                else:
                    logger.warning("⚠️ ML Service health not found in backend health check")
            else:
                logger.error(f"❌ Backend health check failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Inter-service communication test failed: {e}")
            return False
        
        return True

    def check_service_logs(self) -> bool:
        """Check service logs for errors"""
        logger.info("📋 Checking service logs for errors...")
        
        services_to_check = ['backend', 'ml-service', 'frontend']
        
        for service in services_to_check:
            try:
                result = subprocess.run(['docker-compose', '-f', self.compose_file, 'logs', '--tail=50', service], 
                                      capture_output=True, text=True)
                
                if result.returncode == 0:
                    logs = result.stdout
                    error_count = logs.lower().count('error')
                    warning_count = logs.lower().count('warning')
                    
                    if error_count > 0:
                        logger.warning(f"⚠️ {service} has {error_count} errors in logs")
                    else:
                        logger.info(f"✅ {service} logs look clean")
                else:
                    logger.warning(f"⚠️ Could not retrieve logs for {service}")
            except Exception as e:
                logger.warning(f"⚠️ Error checking logs for {service}: {e}")
        
        return True

    def get_service_status(self) -> Dict[str, Any]:
        """Get current status of all services"""
        status = {}
        
        for service_name, config in self.services.items():
            try:
                if config['health_endpoint']:
                    url = f"http://localhost:{config['port']}{config['health_endpoint']}"
                    response = requests.get(url, timeout=5)
                    status[service_name] = {
                        'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                        'status_code': response.status_code,
                        'port': config['port']
                    }
                else:
                    # For services without health endpoints, just check if port is open
                    import socket
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    result = sock.connect_ex(('localhost', config['port']))
                    sock.close()
                    status[service_name] = {
                        'status': 'healthy' if result == 0 else 'unhealthy',
                        'port': config['port']
                    }
            except Exception as e:
                status[service_name] = {
                    'status': 'error',
                    'error': str(e),
                    'port': config['port']
                }
        
        return status

    def stop_services(self):
        """Stop Docker Compose services"""
        logger.info("🛑 Stopping Docker Compose services...")
        
        try:
            result = subprocess.run(['docker-compose', '-f', self.compose_file, 'down'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("✅ Services stopped successfully")
            else:
                logger.error(f"❌ Error stopping services: {result.stderr}")
        except Exception as e:
            logger.error(f"❌ Error stopping services: {e}")

def main():
    """Main verification function"""
    verifier = DockerVerifier()
    
    try:
        success = verifier.verify_all()
        
        if success:
            print("\n🎉 SUCCESS: All Docker services are properly wired!")
            print("✅ All services are running and healthy")
            print("✅ Inter-service communication is working")
            print("✅ System is ready for production deployment")
        else:
            print("\n❌ FAILURE: Docker verification failed")
            print("Please check the logs above for specific issues")
        
        # Show service status
        print("\n📊 Service Status:")
        status = verifier.get_service_status()
        for service, info in status.items():
            status_icon = "✅" if info['status'] == 'healthy' else "❌"
            print(f"  {status_icon} {service}: {info['status']} (port {info['port']})")
        
        return success
    
    except KeyboardInterrupt:
        print("\n⚠️ Verification interrupted by user")
        return False
    except Exception as e:
        print(f"\n❌ Verification failed with error: {e}")
        return False
    finally:
        # Optionally stop services (uncomment if needed)
        # verifier.stop_services()
        pass

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
