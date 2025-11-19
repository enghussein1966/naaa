#!/usr/bin/env python3
"""
Service Manager for Medical AI System
مدير الخدمات لنظام الذكاء الاصطناعي الطبي
"""

import os
import sys
import time
import threading
import subprocess
import signal
import psutil
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import logging

class ServiceManager:
    """Advanced service manager for all system components"""
    
    def __init__(self):
        self.logger = logging.getLogger('service_manager')
        self.services = {}
        self.processes = {}
        self.service_threads = {}
        self.running = False
        
        # Service configurations
        self.service_configs = {
            'main_app': {
                'command': 'python app.py',
                'port': 8080,
                'health_endpoint': '/health',
                'required': True,
                'restart_on_failure': True,
                'max_restarts': 5
            },
            'api_gateway': {
                'command': 'python api_gateway.py',
                'port': 8081,
                'health_endpoint': '/api/health',
                'required': True,
                'restart_on_failure': True,
                'max_restarts': 5
            },
            'ml_models': {
                'command': 'python ml_models_service.py',
                'port': 5001,
                'health_endpoint': '/health',
                'required': True,
                'restart_on_failure': True,
                'max_restarts': 3
            },
            'frontend': {
                'command': 'npm start',
                'port': 3000,
                'health_endpoint': '/',
                'required': False,
                'restart_on_failure': False,
                'max_restarts': 2,
                'cwd': 'frontend'
            },
            'monitoring': {
                'command': 'python monitoring_system.py',
                'port': None,
                'health_endpoint': None,
                'required': False,
                'restart_on_failure': True,
                'max_restarts': 3
            },
            'backup': {
                'command': 'python backup_system.py',
                'port': None,
                'health_endpoint': None,
                'required': False,
                'restart_on_failure': True,
                'max_restarts': 2
            }
        }
    
    def start_service(self, service_name: str) -> bool:
        """Start a specific service"""
        if service_name not in self.service_configs:
            self.logger.error(f"Unknown service: {service_name}")
            return False
        
        config = self.service_configs[service_name]
        
        try:
            self.logger.info(f"Starting service: {service_name}")
            
            # Prepare command
            if service_name == 'frontend' and config.get('cwd'):
                # Frontend needs to run in its directory
                process = subprocess.Popen(
                    config['command'],
                    shell=True,
                    cwd=config['cwd'],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            else:
                process = subprocess.Popen(
                    config['command'],
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            # Store process info
            self.processes[service_name] = {
                'process': process,
                'config': config,
                'start_time': datetime.now(),
                'restart_count': 0,
                'status': 'starting'
            }
            
            # Start monitoring thread
            monitor_thread = threading.Thread(
                target=self._monitor_service,
                args=(service_name,),
                daemon=True
            )
            monitor_thread.start()
            self.service_threads[service_name] = monitor_thread
            
            # Wait for service to start
            time.sleep(3)
            
            # Check if service is healthy
            if self._check_service_health(service_name):
                self.processes[service_name]['status'] = 'running'
                self.logger.info(f"Service {service_name} started successfully")
                return True
            else:
                self.logger.warning(f"Service {service_name} started but health check failed")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to start service {service_name}: {e}")
            return False
    
    def stop_service(self, service_name: str) -> bool:
        """Stop a specific service"""
        if service_name not in self.processes:
            self.logger.warning(f"Service {service_name} is not running")
            return True
        
        try:
            self.logger.info(f"Stopping service: {service_name}")
            
            process_info = self.processes[service_name]
            process = process_info['process']
            
            # Try graceful shutdown first
            process.terminate()
            
            # Wait for graceful shutdown
            try:
                process.wait(timeout=10)
                self.logger.info(f"Service {service_name} stopped gracefully")
            except subprocess.TimeoutExpired:
                # Force kill if graceful shutdown fails
                process.kill()
                process.wait()
                self.logger.warning(f"Service {service_name} was force killed")
            
            # Clean up
            del self.processes[service_name]
            if service_name in self.service_threads:
                del self.service_threads[service_name]
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to stop service {service_name}: {e}")
            return False
    
    def restart_service(self, service_name: str) -> bool:
        """Restart a specific service"""
        self.logger.info(f"Restarting service: {service_name}")
        
        # Stop service
        if not self.stop_service(service_name):
            return False
        
        # Wait a bit
        time.sleep(2)
        
        # Start service
        return self.start_service(service_name)
    
    def start_all_services(self) -> Dict[str, bool]:
        """Start all configured services"""
        self.logger.info("Starting all services...")
        results = {}
        
        # Start required services first
        for service_name, config in self.service_configs.items():
            if config['required']:
                results[service_name] = self.start_service(service_name)
                time.sleep(2)  # Small delay between starts
        
        # Start optional services
        for service_name, config in self.service_configs.items():
            if not config['required']:
                results[service_name] = self.start_service(service_name)
                time.sleep(1)
        
        self.running = True
        return results
    
    def stop_all_services(self):
        """Stop all running services"""
        self.logger.info("Stopping all services...")
        self.running = False
        
        # Stop services in reverse order
        for service_name in reversed(list(self.processes.keys())):
            self.stop_service(service_name)
        
        self.logger.info("All services stopped")
    
    def _monitor_service(self, service_name: str):
        """Monitor a service for failures"""
        while self.running and service_name in self.processes:
            try:
                process_info = self.processes[service_name]
                process = process_info['process']
                config = process_info['config']
                
                # Check if process is still running
                if process.poll() is not None:
                    # Process has terminated
                    self.logger.warning(f"Service {service_name} has terminated")
                    
                    if config['restart_on_failure']:
                        restart_count = process_info['restart_count']
                        max_restarts = config['max_restarts']
                        
                        if restart_count < max_restarts:
                            self.logger.info(f"Restarting service {service_name} (attempt {restart_count + 1})")
                            
                            # Clean up old process
                            del self.processes[service_name]
                            
                            # Restart service
                            if self.start_service(service_name):
                                self.processes[service_name]['restart_count'] = restart_count + 1
                            else:
                                self.logger.error(f"Failed to restart service {service_name}")
                                break
                        else:
                            self.logger.error(f"Service {service_name} exceeded max restart attempts")
                            break
                    else:
                        self.logger.info(f"Service {service_name} will not be restarted")
                        break
                
                # Check service health periodically
                if config.get('health_endpoint'):
                    if not self._check_service_health(service_name):
                        self.logger.warning(f"Service {service_name} health check failed")
                
                time.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                self.logger.error(f"Error monitoring service {service_name}: {e}")
                time.sleep(10)
    
    def _check_service_health(self, service_name: str) -> bool:
        """Check if a service is healthy"""
        if service_name not in self.processes:
            return False
        
        config = self.service_configs[service_name]
        
        # Skip health check for services without endpoints
        if not config.get('health_endpoint') or not config.get('port'):
            return True
        
        try:
            import requests
            
            url = f"http://localhost:{config['port']}{config['health_endpoint']}"
            response = requests.get(url, timeout=5)
            
            return response.status_code == 200
            
        except Exception:
            return False
    
    def get_service_status(self, service_name: str) -> Dict[str, Any]:
        """Get status of a specific service"""
        if service_name not in self.processes:
            return {
                'status': 'not_running',
                'message': 'Service is not running'
            }
        
        process_info = self.processes[service_name]
        process = process_info['process']
        config = process_info['config']
        
        # Get process info
        try:
            ps_process = psutil.Process(process.pid)
            cpu_percent = ps_process.cpu_percent()
            memory_info = ps_process.memory_info()
        except psutil.NoSuchProcess:
            cpu_percent = 0
            memory_info = None
        
        status = {
            'status': process_info['status'],
            'pid': process.pid,
            'start_time': process_info['start_time'].isoformat(),
            'uptime': (datetime.now() - process_info['start_time']).total_seconds(),
            'restart_count': process_info['restart_count'],
            'cpu_percent': cpu_percent,
            'memory_usage': memory_info.rss if memory_info else 0,
            'health_check': self._check_service_health(service_name),
            'config': {
                'port': config.get('port'),
                'required': config['required'],
                'restart_on_failure': config['restart_on_failure']
            }
        }
        
        return status
    
    def get_all_services_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all services"""
        status = {}
        
        for service_name in self.service_configs.keys():
            status[service_name] = self.get_service_status(service_name)
        
        return status
    
    def get_system_resources(self) -> Dict[str, Any]:
        """Get system resource usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_percent': cpu_percent,
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'percent': memory.percent,
                    'used': memory.used
                },
                'disk': {
                    'total': disk.total,
                    'used': disk.used,
                    'free': disk.free,
                    'percent': (disk.used / disk.total) * 100
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get system resources: {e}")
            return {}
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            self.stop_all_services()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

# Global service manager instance
service_manager = None

def get_service_manager() -> ServiceManager:
    """Get global service manager instance"""
    global service_manager
    if service_manager is None:
        service_manager = ServiceManager()
    return service_manager

def main():
    """Main function for testing"""
    print("🔧 Medical AI System - Service Manager")
    print("=" * 50)
    
    manager = ServiceManager()
    manager.setup_signal_handlers()
    
    try:
        # Start all services
        results = manager.start_all_services()
        
        print("\n📊 Service Start Results:")
        for service, success in results.items():
            status = "✅ Started" if success else "❌ Failed"
            print(f"  {service}: {status}")
        
        # Show status
        print("\n📈 Service Status:")
        status = manager.get_all_services_status()
        for service, info in status.items():
            print(f"  {service}: {info['status']} (PID: {info.get('pid', 'N/A')})")
        
        # Show system resources
        print("\n💻 System Resources:")
        resources = manager.get_system_resources()
        print(f"  CPU: {resources.get('cpu_percent', 0):.1f}%")
        print(f"  Memory: {resources.get('memory', {}).get('percent', 0):.1f}%")
        print(f"  Disk: {resources.get('disk', {}).get('percent', 0):.1f}%")
        
        print("\n💡 Press Ctrl+C to stop all services")
        
        # Keep running
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        manager.stop_all_services()
        print("✅ All services stopped")

if __name__ == '__main__':
    main()
