#!/usr/bin/env python3
"""
Quick Start Script for Cross-Platform Medical AI System
سكريبت التشغيل السريع لنظام الذكاء الاصطناعي الطبي المتكامل
"""

import os
import sys
import subprocess
import platform
import time
import json
import asyncio
from pathlib import Path
import argparse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class QuickStart:
    """Quick start manager for the medical AI system"""
    
    def __init__(self):
        self.platform = platform.system().lower()
        self.architecture = platform.machine()
        self.python_version = sys.version_info
        self.project_root = Path(__file__).parent
        
    def check_requirements(self):
مل        """Check system requirements"""
        logger.info("🔍 Checking system requirements...")
        
        # Check Python version
        if self.python_version < (3, 8):
            logger.error("❌ Python 3.8 or higher is required")
            return False
    
        logger.info(f"✅ Python {self.python_version.major}.{self.python_version.minor}.{self.python_version.micro}")
        
        # Check platform
        supported_platforms = ['linux', 'windows', 'darwin']
        if self.platform not in supported_platforms:
            logger.warning(f"⚠️ Platform {self.platform} may not be fully supported")
        else:
            logger.info(f"✅ Platform: {self.platform}")
        
        # Check architecture
        logger.info(f"✅ Architecture: {self.architecture}")
        
        # Check available memory
        try:
            import psutil
            memory = psutil.virtual_memory()
            memory_gb = memory.total / (1024**3)
            logger.info(f"✅ Available Memory: {memory_gb:.1f} GB")
            
            if memory_gb < 4:
                logger.warning("⚠️ Less than 4GB RAM detected. Performance may be limited.")
        except ImportError:
            logger.info("ℹ️ psutil not available, skipping memory check")
        
        # Check disk space
        try:
            disk = psutil.disk_usage('/')
            disk_gb = disk.free / (1024**3)
            logger.info(f"✅ Available Disk Space: {disk_gb:.1f} GB")
            
            if disk_gb < 10:
                logger.warning("⚠️ Less than 10GB free disk space detected.")
        except ImportError:
            logger.info("ℹ️ psutil not available, skipping disk check")
        
        return True
        
    def create_directories(self):
        """Create necessary directories"""
        logger.info("📁 Creating necessary directories...")
        
        directories = [
            'databases',
            'models',
            'logs',
            'config',
            'templates',
            'static',
            'uploads',
            'backup',
            'monitoring',
            'scripts'
        ]
        
        for directory in directories:
            dir_path = self.project_root / directory
            dir_path.mkdir(exist_ok=True)
            logger.info(f"✅ Created: {directory}/")
    
    def install_dependencies(self, minimal=False):
        """Install Python dependencies"""
        logger.info("📦 Installing dependencies...")
        
        try:
            if minimal:
                requirements_file = "requirements.txt"
            else:
                requirements_file = "requirements_cross_platform.txt"
            
            if not (self.project_root / requirements_file).exists():
                logger.error(f"❌ Requirements file {requirements_file} not found")
                return False
            
            # Install dependencies
            cmd = [sys.executable, "-m", "pip", "install", "-r", requirements_file]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode == 0:
                logger.info("✅ Dependencies installed successfully")
                return True
            else:
                logger.error(f"❌ Failed to install dependencies: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error installing dependencies: {e}")
            return False
    
    def setup_database(self):
        """Setup database"""
        logger.info("🗄️ Setting up database...")
        
        try:
            # Import database manager
            sys.path.append(str(self.project_root))
            from cross_platform_database_system import init_database_manager
            
            # Initialize database
            async def setup_db():
                manager = init_database_manager()
                await manager.connect_all_databases()
                health_results = await manager.health_check_all()
                
                for platform, status in health_results.items():
                    if status:
                        logger.info(f"✅ Database {platform}: Connected")
                    else:
                        logger.warning(f"⚠️ Database {platform}: Connection failed")
                
                await manager.disconnect_all_databases()
            
            asyncio.run(setup_db())
            logger.info("✅ Database setup completed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Database setup failed: {e}")
            return False
    
    def start_services(self, service_type="all"):
        """Start system services"""
        logger.info(f"🚀 Starting {service_type} services...")
        
        try:
            if service_type == "all":
                # Start complete system
                cmd = [sys.executable, "run_cross_platform_system.py"]
            else:
                # Start specific service
                cmd = [sys.executable, "run_cross_platform_system.py", "--service", service_type]
            
            # Start in background
            process = subprocess.Popen(cmd, cwd=self.project_root)
            
            # Wait a bit for services to start
            time.sleep(5)
            
            if process.poll() is None:
                logger.info("✅ Services started successfully")
                logger.info("🌐 Service URLs:")
                logger.info("   Main App: http://localhost:8080")
                logger.info("   Clinical: http://localhost:8000")
                logger.info("   API: http://localhost:5000")
                logger.info("   Frontend: http://localhost:3000")
                logger.info("   Analytics: http://localhost:8050")
                logger.info("   AGI: http://localhost:5008")
                logger.info("")
                logger.info("Press Ctrl+C to stop services")
                
                try:
                    process.wait()
                except KeyboardInterrupt:
                    logger.info("🛑 Stopping services...")
                    process.terminate()
                    process.wait()
                    logger.info("✅ Services stopped")
                
                return True
            else:
                logger.error("❌ Failed to start services")
                return False

        except Exception as e:
            logger.error(f"❌ Error starting services: {e}")
            return False
    
    def health_check(self):
        """Perform health check"""
        logger.info("🏥 Performing health check...")
        
        try:
            import requests
            
            services = {
                "Main App": "http://localhost:8080/api/health",
                "Clinical": "http://localhost:8000/health",
                "API": "http://localhost:5000/api/health",
                "Frontend": "http://localhost:3000",
                "Analytics": "http://localhost:8050/health",
                "AGI": "http://localhost:5008/agi/health"
            }
            
            results = {}
            
            for service_name, url in services.items():
                try:
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200:
                        results[service_name] = "✅ Healthy"
                        logger.info(f"✅ {service_name}: Healthy")
                    else:
                        results[service_name] = f"⚠️ Status {response.status_code}"
                        logger.warning(f"⚠️ {service_name}: Status {response.status_code}")
                except requests.exceptions.RequestException:
                    results[service_name] = "❌ Unavailable"
                    logger.error(f"❌ {service_name}: Unavailable")
            
            return results
            
        except ImportError:
            logger.warning("⚠️ requests not available, skipping health check")
            return {}
    
    def docker_setup(self):
        """Setup Docker environment"""
        logger.info("🐳 Setting up Docker environment...")
        
        try:
            # Check if Docker is available
            result = subprocess.run(["docker", "--version"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.error("❌ Docker not found. Please install Docker first.")
                return False
            
            logger.info(f"✅ Docker: {result.stdout.strip()}")
            
            # Check if Docker Compose is available
            result = subprocess.run(["docker-compose", "--version"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.error("❌ Docker Compose not found. Please install Docker Compose first.")
                return False
            
            logger.info(f"✅ Docker Compose: {result.stdout.strip()}")
            
            # Build and start containers
            logger.info("🔨 Building Docker containers...")
            result = subprocess.run(["docker-compose", "-f", "docker-compose-cross-platform.yml", "build"], 
                                  cwd=self.project_root)
            
            if result.returncode == 0:
                logger.info("✅ Docker containers built successfully")
                
                logger.info("🚀 Starting Docker services...")
                result = subprocess.run(["docker-compose", "-f", "docker-compose-cross-platform.yml", "up", "-d"], 
                                      cwd=self.project_root)
                
                if result.returncode == 0:
                    logger.info("✅ Docker services started successfully")
                    logger.info("🌐 Service URLs:")
                    logger.info("   Main App: http://localhost:8080")
                    logger.info("   Clinical: http://localhost:8000")
                    logger.info("   API: http://localhost:5000")
                    logger.info("   Frontend: http://localhost:3000")
                    logger.info("   Analytics: http://localhost:8050")
                    logger.info("   AGI: http://localhost:5008")
                    logger.info("   Grafana: http://localhost:3001")
                    logger.info("   Kibana: http://localhost:5601")
                    logger.info("   Vault: http://localhost:8200")
                    return True
                else:
                    logger.error("❌ Failed to start Docker services")
                    return False
            else:
                logger.error("❌ Failed to build Docker containers")
                return False
                
        except Exception as e:
            logger.error(f"❌ Docker setup failed: {e}")
            return False
    
    def run_tests(self):
        """Run system tests"""
        logger.info("🧪 Running system tests...")
        
        try:
            cmd = [sys.executable, "-m", "pytest", "tests/", "-v"]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode == 0:
                logger.info("✅ All tests passed")
                return True
            else:
                logger.error(f"❌ Some tests failed: {result.stderr}")
                return False
        
        except Exception as e:
            logger.error(f"❌ Error running tests: {e}")
            return False

    def show_info(self):
        """Show system information"""
        logger.info("📊 System Information:")
        logger.info(f"   Platform: {self.platform}")
        logger.info(f"   Architecture: {self.architecture}")
        logger.info(f"   Python: {self.python_version.major}.{self.python_version.minor}.{self.python_version.micro}")
        logger.info(f"   Project Root: {self.project_root}")
        
        # Show available files
        logger.info("📁 Available Components:")
        components = [
            ("Main App", "app.py"),
            ("Clinical System", "clinical_system/"),
            ("Cross-Platform API", "cross_platform_integration_system.py"),
            ("Frontend System", "cross_platform_frontend_system.py"),
            ("Database System", "cross_platform_database_system.py"),
            ("AGI System", "agi_medical_system.py"),
            ("Web App", "my-app/"),
            ("Desktop App", "s-qal/"),
            ("Docker Setup", "docker-compose-cross-platform.yml"),
            ("Requirements", "requirements_cross_platform.txt")
        ]
        
        for name, path in components:
            if (self.project_root / path).exists():
                logger.info(f"   ✅ {name}: {path}")
            else:
                logger.info(f"   ❌ {name}: {path} (missing)")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Quick Start for Cross-Platform Medical AI System')
    parser.add_argument('--check', action='store_true', help='Check system requirements only')
    parser.add_argument('--setup', action='store_true', help='Setup system (install dependencies, create directories)')
    parser.add_argument('--start', action='store_true', help='Start all services')
    parser.add_argument('--service', type=str, help='Start specific service (main, clinical, api, frontend, analytics, agi)')
    parser.add_argument('--docker', action='store_true', help='Setup and start Docker environment')
    parser.add_argument('--health', action='store_true', help='Perform health check')
    parser.add_argument('--test', action='store_true', help='Run system tests')
    parser.add_argument('--info', action='store_true', help='Show system information')
    parser.add_argument('--minimal', action='store_true', help='Install minimal dependencies only')
    
    args = parser.parse_args()
    
    # Create quick start instance
    quick_start = QuickStart()
    
    # Show banner
    print("="*60)
    print("🏥 Cross-Platform Medical AI System - Quick Start")
    print("="*60)
    print(f"🖥️  Platform: {quick_start.platform.title()}")
    print(f"🔧 Architecture: {quick_start.architecture}")
    print(f"🐍 Python: {quick_start.python_version.major}.{quick_start.python_version.minor}.{quick_start.python_version.micro}")
    print("="*60)
    
    # Execute requested actions
    if args.info:
        quick_start.show_info()
        return
    
    if args.check:
        quick_start.check_requirements()
        return
    
    if args.setup:
        if not quick_start.check_requirements():
            logger.error("❌ System requirements not met")
            return
        
        quick_start.create_directories()
        quick_start.install_dependencies(minimal=args.minimal)
        quick_start.setup_database()
        logger.info("✅ Setup completed successfully")
        return
    
    if args.docker:
        quick_start.docker_setup()
        return
    
    if args.health:
        quick_start.health_check()
        return
    
    if args.test:
        quick_start.run_tests()
        return
    
    if args.start or args.service:
        service_type = args.service if args.service else "all"
        quick_start.start_services(service_type)
        return
    
    # Default: interactive mode
    print("\n🎯 Quick Start Options:")
    print("1. Check system requirements")
    print("2. Setup system (install dependencies, create directories)")
    print("3. Start all services")
    print("4. Start specific service")
    print("5. Setup Docker environment")
    print("6. Perform health check")
    print("7. Run system tests")
    print("8. Show system information")
    print("9. Exit")
    
    while True:
        try:
            choice = input("\n📝 Enter your choice (1-9): ").strip()
            
            if choice == "1":
                quick_start.check_requirements()
            elif choice == "2":
                if quick_start.check_requirements():
                    quick_start.create_directories()
                    quick_start.install_dependencies()
                    quick_start.setup_database()
                    logger.info("✅ Setup completed successfully")
                else:
                    logger.error("❌ System requirements not met")
            elif choice == "3":
                quick_start.start_services("all")
            elif choice == "4":
                print("\nAvailable services:")
                print("- main: Main application")
                print("- clinical: Clinical system")
                print("- api: Cross-platform API")
                print("- frontend: Web frontend")
                print("- analytics: Analytics dashboard")
                print("- agi: AGI system")
                service = input("Enter service name: ").strip()
                if service:
                    quick_start.start_services(service)
            elif choice == "5":
                quick_start.docker_setup()
            elif choice == "6":
                quick_start.health_check()
            elif choice == "7":
                quick_start.run_tests()
            elif choice == "8":
                quick_start.show_info()
            elif choice == "9":
                logger.info("👋 Goodbye!")
                break
            else:
                logger.warning("⚠️ Invalid choice. Please enter a number between 1-9.")
                
        except KeyboardInterrupt:
            logger.info("\n👋 Goodbye!")
            break
        except Exception as e:
            logger.error(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 