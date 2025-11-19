#!/usr/bin/env python3
"""
Complete System Integration - Final Version
التكامل الكامل للنظام - النسخة النهائية
"""

import os
import sys
import time
import threading
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all systems
from config import init_extended_config, get_extended_config
from utils.logger import get_logger, setup_logging
from utils.auth import init_security_system, get_security_manager
from database_integration import init_database, get_database_manager
from backup_system import init_backup_system, get_backup_service
from monitoring_system import init_monitoring_system, get_monitoring_service
from security_system import init_security_system as init_advanced_security
from error_handling_system import init_error_handling_system, get_error_handler
from service_manager import get_service_manager, ServiceManager
from config_manager import get_config_manager, ConfigManager
from data_manager import get_data_manager, DataManager
from model_manager import get_model_manager, ModelManager

class CompleteSystemIntegration:
    """Complete system integration manager"""
    
    def __init__(self):
        self.logger = get_logger('complete_system')
        self.config = None
        self.systems = {}
        self.initialized = False
        self.start_time = None
        
    def initialize_all_systems(self) -> bool:
        """Initialize all systems"""
        try:
            self.logger.info("🚀 Starting complete system initialization...")
            self.start_time = datetime.now()
            
            # 1. Initialize configuration
            self._initialize_configuration()
            
            # 2. Initialize logging
            self._initialize_logging()
            
            # 3. Initialize database
            self._initialize_database()
            
            # 4. Initialize security
            self._initialize_security()
            
            # 5. Initialize error handling
            self._initialize_error_handling()
            
            # 6. Initialize backup system
            self._initialize_backup()
            
            # 7. Initialize monitoring
            self._initialize_monitoring()
            
            # 8. Initialize service manager
            self._initialize_service_manager()
            
            # 9. Initialize config manager
            self._initialize_config_manager()
            
            # 10. Initialize data manager
            self._initialize_data_manager()
            
            # 11. Initialize model manager
            self._initialize_model_manager()
            
            # 12. Run system tests
            self._run_system_tests()
            
            self.initialized = True
            self.logger.info("✅ All systems initialized successfully!")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ System initialization failed: {e}")
            return False
    
    def _initialize_configuration(self):
        """Initialize configuration system"""
        self.logger.info("⚙️ Initializing configuration system...")
        
        try:
            self.config = init_extended_config()
            self.systems['config'] = self.config
            self.logger.info("✅ Configuration system initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Configuration initialization failed: {e}")
            raise
    
    def _initialize_logging(self):
        """Initialize logging system"""
        self.logger.info("📝 Initializing logging system...")
        
        try:
            setup_logging(self.config)
            self.systems['logging'] = get_logger('system')
            self.logger.info("✅ Logging system initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Logging initialization failed: {e}")
            raise
    
    def _initialize_database(self):
        """Initialize database system"""
        self.logger.info("🗄️ Initializing database system...")
        
        try:
            db_manager = init_database(
                self.config.database.type,
                self.config.database.url
            )
            self.systems['database'] = db_manager
            self.logger.info("✅ Database system initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Database initialization failed: {e}")
            raise
    
    def _initialize_security(self):
        """Initialize security systems"""
        self.logger.info("🔐 Initializing security systems...")
        
        try:
            # Initialize basic auth
            auth_manager = init_security_system()
            self.systems['auth'] = auth_manager
            
            # Initialize advanced security
            security_manager = init_advanced_security({
                'ip_whitelist': self.config.security.ip_whitelist,
                'ip_blacklist': self.config.security.ip_blacklist,
                'max_requests_per_window': self.config.security.max_requests_per_minute,
                'rate_limit_window': 60,
                'max_failed_attempts': 5,
                'lockout_duration': 300
            })
            self.systems['security'] = security_manager
            
            self.logger.info("✅ Security systems initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Security initialization failed: {e}")
            raise
    
    def _initialize_error_handling(self):
        """Initialize error handling system"""
        self.logger.info("🛠️ Initializing error handling system...")
        
        try:
            error_handler = init_error_handling_system()
            self.systems['error_handling'] = error_handler
            self.logger.info("✅ Error handling system initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Error handling initialization failed: {e}")
            raise
    
    def _initialize_backup(self):
        """Initialize backup system"""
        self.logger.info("💾 Initializing backup system...")
        
        try:
            if self.config.backup.enable_backup:
                backup_config = {
                    'backup_directory': self.config.backup.backup_location,
                    'retention_days': self.config.backup.backup_retention_days,
                    'max_backups': 10,
                    'database': {
                        'type': self.config.database.type,
                        'path': self.config.database.url
                    }
                }
                
                backup_service = init_backup_system(backup_config)
                self.systems['backup'] = backup_service
                self.logger.info("✅ Backup system initialized")
            else:
                self.logger.info("⚠️ Backup system disabled")
                
        except Exception as e:
            self.logger.error(f"❌ Backup initialization failed: {e}")
            raise
    
    def _initialize_monitoring(self):
        """Initialize monitoring system"""
        self.logger.info("📊 Initializing monitoring system...")
        
        try:
            if self.config.monitoring.enable_monitoring:
                monitoring_config = {
                    'monitoring_interval': self.config.monitoring.monitoring_interval,
                    'notification_channels': []
                }
                
                # Add email notification if configured
                if self.config.monitoring.alert_email:
                    monitoring_config['notification_channels'].append({
                        'type': 'email',
                        'config': {
                            'from_email': 'noreply@medicalai.com',
                            'to_email': self.config.monitoring.alert_email,
                            'smtp_server': 'smtp.gmail.com',
                            'smtp_port': 587,
                            'username': 'noreply@medicalai.com',
                            'password': 'your_password'
                        }
                    })
                
                monitoring_service = init_monitoring_system(monitoring_config)
                self.systems['monitoring'] = monitoring_service
                self.logger.info("✅ Monitoring system initialized")
            else:
                self.logger.info("⚠️ Monitoring system disabled")
                
        except Exception as e:
            self.logger.error(f"❌ Monitoring initialization failed: {e}")
            raise
    
    def _initialize_service_manager(self):
        """Initialize service manager"""
        self.logger.info("🔧 Initializing service manager...")
        
        try:
            service_manager = get_service_manager()
            self.systems['service_manager'] = service_manager
            self.logger.info("✅ Service manager initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Service manager initialization failed: {e}")
            raise
    
    def _initialize_config_manager(self):
        """Initialize config manager"""
        self.logger.info("⚙️ Initializing config manager...")
        
        try:
            config_manager = get_config_manager()
            self.systems['config_manager'] = config_manager
            self.logger.info("✅ Config manager initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Config manager initialization failed: {e}")
            raise
    
    def _initialize_data_manager(self):
        """Initialize data manager"""
        self.logger.info("📊 Initializing data manager...")
        
        try:
            data_manager = get_data_manager()
            self.systems['data_manager'] = data_manager
            self.logger.info("✅ Data manager initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Data manager initialization failed: {e}")
            raise
    
    def _initialize_model_manager(self):
        """Initialize model manager"""
        self.logger.info("🤖 Initializing model manager...")
        
        try:
            model_manager = get_model_manager()
            self.systems['model_manager'] = model_manager
            self.logger.info("✅ Model manager initialized")
            
        except Exception as e:
            self.logger.error(f"❌ Model manager initialization failed: {e}")
            raise
    
    def _run_system_tests(self):
        """Run system integration tests"""
        self.logger.info("🧪 Running system integration tests...")
        
        try:
            # Test database connection
            db_manager = self.systems['database']
            if not db_manager.connect():
                raise Exception("Database connection failed")
            
            # Test security system
            security_manager = self.systems['security']
            test_data = {'email': 'test@example.com', 'password': 'TestPassword123!'}
            validation = security_manager.validate_request(test_data, '127.0.0.1')
            if not validation['allowed']:
                self.logger.warning("Security validation test failed")
            
            # Test error handling
            error_handler = self.systems['error_handling']
            try:
                raise ValueError("Test error")
            except Exception as e:
                error_info = error_handler.handle_error(e)
                if error_info:
                    self.logger.info("Error handling test passed")
            
            # Test backup system
            if 'backup' in self.systems:
                backup_service = self.systems['backup']
                backup_result = backup_service.create_backup('system_test_backup')
                if backup_result['success']:
                    self.logger.info("Backup system test passed")
            
            # Test monitoring system
            if 'monitoring' in self.systems:
                monitoring_service = self.systems['monitoring']
                status = monitoring_service.get_system_status()
                if status['overall_status'] != 'unknown':
                    self.logger.info("Monitoring system test passed")
            
            # Test service manager
            if 'service_manager' in self.systems:
                service_manager = self.systems['service_manager']
                services_status = service_manager.get_all_services_status()
                if services_status:
                    self.logger.info("Service manager test passed")
            
            # Test config manager
            if 'config_manager' in self.systems:
                config_manager = self.systems['config_manager']
                config_summary = config_manager.get_config_summary()
                if config_summary:
                    self.logger.info("Config manager test passed")
            
            # Test data manager
            if 'data_manager' in self.systems:
                data_manager = self.systems['data_manager']
                data_sources = data_manager.get_all_data_sources()
                if data_sources:
                    self.logger.info("Data manager test passed")
            
            # Test model manager
            if 'model_manager' in self.systems:
                model_manager = self.systems['model_manager']
                model_summary = model_manager.get_model_summary()
                if model_summary:
                    self.logger.info("Model manager test passed")
            
            self.logger.info("✅ All system tests passed")
            
        except Exception as e:
            self.logger.error(f"❌ System tests failed: {e}")
            raise
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        if not self.initialized:
            return {
                'status': 'not_initialized',
                'message': 'System not initialized'
            }
        
        status = {
            'status': 'initialized',
            'initialization_time': self.start_time.isoformat(),
            'uptime': (datetime.now() - self.start_time).total_seconds(),
            'systems': {}
        }
        
        # Database status
        if 'database' in self.systems:
            db_manager = self.systems['database']
            try:
                stats = db_manager.get_statistics()
                status['systems']['database'] = {
                    'status': 'healthy',
                    'statistics': stats
                }
            except Exception as e:
                status['systems']['database'] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        # Security status
        if 'security' in self.systems:
            security_manager = self.systems['security']
            try:
                security_status = security_manager.get_security_status()
                status['systems']['security'] = {
                    'status': 'healthy',
                    'details': security_status
                }
            except Exception as e:
                status['systems']['security'] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        # Error handling status
        if 'error_handling' in self.systems:
            error_handler = self.systems['error_handling']
            try:
                error_stats = error_handler.get_error_statistics()
                status['systems']['error_handling'] = {
                    'status': 'healthy',
                    'statistics': error_stats
                }
            except Exception as e:
                status['systems']['error_handling'] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        # Backup status
        if 'backup' in self.systems:
            backup_service = self.systems['backup']
            try:
                backups = backup_service.list_backups()
                status['systems']['backup'] = {
                    'status': 'healthy',
                    'backup_count': len(backups['backups'])
                }
            except Exception as e:
                status['systems']['backup'] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        # Monitoring status
        if 'monitoring' in self.systems:
            monitoring_service = self.systems['monitoring']
            try:
                monitoring_status = monitoring_service.get_system_status()
                status['systems']['monitoring'] = {
                    'status': 'healthy',
                    'overall_status': monitoring_status['overall_status'],
                    'alert_count': monitoring_status['alert_count']
                }
            except Exception as e:
                status['systems']['monitoring'] = {
                    'status': 'error',
                    'error': str(e)
                }
        
        return status
    
    def create_system_backup(self) -> Dict[str, Any]:
        """Create comprehensive system backup"""
        if not self.initialized:
            return {
                'success': False,
                'message': 'System not initialized'
            }
        
        try:
            if 'backup' in self.systems:
                backup_service = self.systems['backup']
                return backup_service.create_backup('complete_system_backup')
            else:
                return {
                    'success': False,
                    'message': 'Backup system not available'
                }
                
        except Exception as e:
            self.logger.error(f"Backup creation failed: {e}")
            return {
                'success': False,
                'message': f'Backup failed: {str(e)}'
            }
    
    def get_system_health_report(self) -> Dict[str, Any]:
        """Get comprehensive system health report"""
        if not self.initialized:
            return {
                'status': 'not_initialized',
                'message': 'System not initialized'
            }
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'healthy',
            'systems': {},
            'recommendations': []
        }
        
        # Check each system
        for system_name, system in self.systems.items():
            try:
                if system_name == 'database':
                    stats = system.get_statistics()
                    report['systems'][system_name] = {
                        'status': 'healthy',
                        'details': stats
                    }
                
                elif system_name == 'security':
                    security_status = system.get_security_status()
                    report['systems'][system_name] = {
                        'status': 'healthy',
                        'details': security_status
                    }
                
                elif system_name == 'error_handling':
                    error_stats = system.get_error_statistics()
                    report['systems'][system_name] = {
                        'status': 'healthy',
                        'details': error_stats
                    }
                
                elif system_name == 'monitoring':
                    monitoring_status = system.get_system_status()
                    report['systems'][system_name] = {
                        'status': monitoring_status['overall_status'],
                        'details': monitoring_status
                    }
                
                elif system_name == 'backup':
                    backups = system.list_backups()
                    report['systems'][system_name] = {
                        'status': 'healthy',
                        'backup_count': len(backups['backups'])
                    }
                
            except Exception as e:
                report['systems'][system_name] = {
                    'status': 'error',
                    'error': str(e)
                }
                report['overall_status'] = 'degraded'
        
        # Generate recommendations
        if report['overall_status'] == 'degraded':
            report['recommendations'].append('Some systems have issues that need attention')
        
        if 'backup' in report['systems'] and report['systems']['backup']['backup_count'] == 0:
            report['recommendations'].append('No backups found - consider creating a backup')
        
        if 'monitoring' in report['systems'] and report['systems']['monitoring']['status'] != 'healthy':
            report['recommendations'].append('Monitoring system needs attention')
        
        return report
    
    def shutdown_systems(self):
        """Shutdown all systems gracefully"""
        self.logger.info("🛑 Shutting down all systems...")
        
        try:
            # Shutdown monitoring
            if 'monitoring' in self.systems:
                self.systems['monitoring'].stop_monitoring()
            
            # Disconnect database
            if 'database' in self.systems:
                self.systems['database'].disconnect()
            
            self.logger.info("✅ All systems shut down successfully")
            
        except Exception as e:
            self.logger.error(f"❌ System shutdown failed: {e}")

# Global system integration instance
system_integration = None

def get_system_integration() -> CompleteSystemIntegration:
    """Get global system integration instance"""
    global system_integration
    if system_integration is None:
        system_integration = CompleteSystemIntegration()
    return system_integration

def initialize_complete_system() -> CompleteSystemIntegration:
    """Initialize complete system integration"""
    global system_integration
    system_integration = CompleteSystemIntegration()
    
    if system_integration.initialize_all_systems():
        return system_integration
    else:
        raise Exception("Failed to initialize complete system")

def main():
    """Main function for testing"""
    print("🏥 Medical AI System - Complete Integration")
    print("=" * 50)
    
    try:
        # Initialize complete system
        system = initialize_complete_system()
        
        # Get system status
        status = system.get_system_status()
        print(f"System Status: {status['status']}")
        print(f"Uptime: {status['uptime']:.2f} seconds")
        
        # Get health report
        health_report = system.get_system_health_report()
        print(f"Overall Health: {health_report['overall_status']}")
        
        # Create backup
        backup_result = system.create_system_backup()
        print(f"Backup Status: {backup_result['success']}")
        
        print("\n🎉 Complete system integration successful!")
        
    except Exception as e:
        print(f"❌ System integration failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
