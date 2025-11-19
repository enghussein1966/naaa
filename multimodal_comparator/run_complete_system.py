#!/usr/bin/env python3
"""
Complete System Runner for Medical AI
مشغل النظام الكامل للذكاء الاصطناعي الطبي
"""

import os
import sys
import time
import argparse
import signal
from pathlib import Path
from typing import Dict, Any

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from complete_system_integration_final import initialize_complete_system, get_system_integration
from service_manager import get_service_manager
from config_manager import get_config_manager
from utils.logger import get_logger, setup_logging

class CompleteSystemRunner:
    """Complete system runner with all features"""
    
    def __init__(self):
        self.logger = get_logger('system_runner')
        self.system_integration = None
        self.service_manager = None
        self.config_manager = None
        self.running = False
        
    def initialize(self, config_file: str = None):
        """Initialize the complete system"""
        try:
            self.logger.info("🚀 Initializing Complete Medical AI System...")
            
            # Initialize configuration
            self.config_manager = get_config_manager()
            if config_file:
                self.config_manager.load_config(config_file)
            
            # Setup logging
            setup_logging(self.config_manager)
            
            # Initialize system integration
            self.system_integration = initialize_complete_system()
            
            # Initialize service manager
            self.service_manager = get_service_manager()
            
            self.logger.info("✅ System initialization completed successfully!")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ System initialization failed: {e}")
            return False
    
    def start_services(self):
        """Start all services"""
        try:
            self.logger.info("🔧 Starting all services...")
            
            # Start services using service manager
            results = self.service_manager.start_all_services()
            
            # Show results
            for service, success in results.items():
                status = "✅ Started" if success else "❌ Failed"
                self.logger.info(f"  {service}: {status}")
            
            self.running = True
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to start services: {e}")
            return False
    
    def stop_services(self):
        """Stop all services"""
        try:
            self.logger.info("🛑 Stopping all services...")
            
            if self.service_manager:
                self.service_manager.stop_all_services()
            
            if self.system_integration:
                self.system_integration.shutdown_systems()
            
            self.running = False
            self.logger.info("✅ All services stopped")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to stop services: {e}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        status = {
            'timestamp': time.time(),
            'running': self.running,
            'systems': {}
        }
        
        try:
            # System integration status
            if self.system_integration:
                integration_status = self.system_integration.get_system_status()
                status['systems']['integration'] = integration_status
            
            # Service manager status
            if self.service_manager:
                services_status = self.service_manager.get_all_services_status()
                status['systems']['services'] = services_status
                
                # System resources
                resources = self.service_manager.get_system_resources()
                status['systems']['resources'] = resources
            
            # Config manager status
            if self.config_manager:
                config_summary = self.config_manager.get_config_summary()
                status['systems']['config'] = config_summary
            
        except Exception as e:
            self.logger.error(f"Failed to get system status: {e}")
            status['error'] = str(e)
        
        return status
    
    def create_backup(self) -> Dict[str, Any]:
        """Create system backup"""
        try:
            if self.system_integration:
                return self.system_integration.create_system_backup()
            else:
                return {
                    'success': False,
                    'message': 'System integration not available'
                }
        except Exception as e:
            self.logger.error(f"Backup creation failed: {e}")
            return {
                'success': False,
                'message': f'Backup failed: {str(e)}'
            }
    
    def get_health_report(self) -> Dict[str, Any]:
        """Get system health report"""
        try:
            if self.system_integration:
                return self.system_integration.get_system_health_report()
            else:
                return {
                    'status': 'not_initialized',
                    'message': 'System integration not available'
                }
        except Exception as e:
            self.logger.error(f"Health report generation failed: {e}")
            return {
                'status': 'error',
                'message': f'Health report failed: {str(e)}'
            }
    
    def run_interactive_mode(self):
        """Run in interactive mode"""
        print("\n🎮 Interactive Mode - Medical AI System")
        print("=" * 50)
        print("Available commands:")
        print("  status    - Show system status")
        print("  health    - Show health report")
        print("  backup    - Create system backup")
        print("  services  - Show services status")
        print("  config    - Show configuration")
        print("  restart   - Restart all services")
        print("  stop      - Stop all services")
        print("  quit      - Exit the system")
        print("=" * 50)
        
        while self.running:
            try:
                command = input("\n> ").strip().lower()
                
                if command == 'quit' or command == 'exit':
                    break
                elif command == 'status':
                    status = self.get_system_status()
                    print(f"\n📊 System Status:")
                    print(f"  Running: {status['running']}")
                    if 'systems' in status:
                        for system, info in status['systems'].items():
                            print(f"  {system}: {info}")
                
                elif command == 'health':
                    health = self.get_health_report()
                    print(f"\n🏥 Health Report:")
                    print(f"  Status: {health.get('overall_status', 'unknown')}")
                    if 'recommendations' in health:
                        print("  Recommendations:")
                        for rec in health['recommendations']:
                            print(f"    - {rec}")
                
                elif command == 'backup':
                    print("\n💾 Creating backup...")
                    backup_result = self.create_backup()
                    print(f"  Success: {backup_result['success']}")
                    print(f"  Message: {backup_result['message']}")
                
                elif command == 'services':
                    if self.service_manager:
                        services = self.service_manager.get_all_services_status()
                        print(f"\n🔧 Services Status:")
                        for service, info in services.items():
                            print(f"  {service}: {info['status']} (PID: {info.get('pid', 'N/A')})")
                
                elif command == 'config':
                    if self.config_manager:
                        config = self.config_manager.get_config_summary()
                        print(f"\n⚙️ Configuration:")
                        for key, value in config.items():
                            if key != 'validation_issues':
                                print(f"  {key}: {value}")
                
                elif command == 'restart':
                    print("\n🔄 Restarting services...")
                    self.stop_services()
                    time.sleep(2)
                    self.start_services()
                
                elif command == 'stop':
                    print("\n🛑 Stopping services...")
                    self.stop_services()
                
                else:
                    print("❌ Unknown command. Type 'quit' to exit.")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\n👋 Goodbye!")
    
    def run_daemon_mode(self):
        """Run in daemon mode"""
        self.logger.info("🔄 Running in daemon mode...")
        
        try:
            while self.running:
                # Check system health
                health = self.get_health_report()
                if health.get('overall_status') == 'unhealthy':
                    self.logger.warning("System health is unhealthy")
                
                # Sleep for a minute
                time.sleep(60)
                
        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal")
        except Exception as e:
            self.logger.error(f"Daemon mode error: {e}")
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            self.stop_services()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Medical AI System - Complete Runner")
    parser.add_argument('--config', '-c', help='Configuration file path')
    parser.add_argument('--mode', '-m', choices=['interactive', 'daemon'], 
                       default='interactive', help='Run mode')
    parser.add_argument('--start-services', '-s', action='store_true', 
                       help='Start services automatically')
    parser.add_argument('--backup', '-b', action='store_true', 
                       help='Create backup before starting')
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Create runner
    runner = CompleteSystemRunner()
    runner.setup_signal_handlers()
    
    try:
        # Initialize system
        if not runner.initialize(args.config):
            print("❌ System initialization failed!")
            sys.exit(1)
        
        # Create backup if requested
        if args.backup:
            print("💾 Creating backup...")
            backup_result = runner.create_backup()
            if backup_result['success']:
                print("✅ Backup created successfully")
            else:
                print(f"❌ Backup failed: {backup_result['message']}")
        
        # Start services if requested
        if args.start_services:
            if not runner.start_services():
                print("❌ Failed to start services!")
                sys.exit(1)
        
        # Run in specified mode
        if args.mode == 'interactive':
            runner.run_interactive_mode()
        else:
            runner.run_daemon_mode()
    
    except Exception as e:
        print(f"❌ System error: {e}")
        sys.exit(1)
    
    finally:
        runner.stop_services()

if __name__ == '__main__':
    main()
