#!/usr/bin/env python3
"""
Test imports for Medical AI System
اختبار الاستيرادات لنظام الذكاء الاصطناعي الطبي
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all imports"""
    print("🧪 Testing imports...")
    
    try:
        # Test config imports
        print("  Testing config...")
        from config import init_extended_config, get_extended_config
        print("    ✅ Config imports OK")
        
        # Test utils imports
        print("  Testing utils...")
        from utils.logger import get_logger, setup_logging
        from utils.auth import init_security_system, get_security_manager
        print("    ✅ Utils imports OK")
        
        # Test system imports
        print("  Testing systems...")
        from database_integration import init_database, get_database_manager
        from backup_system import init_backup_system, get_backup_service
        from monitoring_system import init_monitoring_system, get_monitoring_service
        from security_system import init_security_system as init_advanced_security
        from error_handling_system import init_error_handling_system, get_error_handler
        print("    ✅ System imports OK")
        
        # Test manager imports
        print("  Testing managers...")
        from service_manager import get_service_manager, ServiceManager
        from config_manager import get_config_manager, ConfigManager
        from data_manager import get_data_manager, DataManager
        from model_manager import get_model_manager, ModelManager
        print("    ✅ Manager imports OK")
        
        print("\n🎉 All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality"""
    print("\n🔧 Testing basic functionality...")
    
    try:
        # Test config manager
        print("  Testing config manager...")
        from config_manager import get_config_manager
        config = get_config_manager()
        summary = config.get_config_summary()
        print(f"    ✅ Config manager OK - Database: {summary.get('database_type')}")
        
        # Test data manager
        print("  Testing data manager...")
        from data_manager import get_data_manager
        data_manager = get_data_manager()
        sources = data_manager.get_all_data_sources()
        print(f"    ✅ Data manager OK - Sources: {len(sources)}")
        
        # Test model manager
        print("  Testing model manager...")
        from model_manager import get_model_manager
        model_manager = get_model_manager()
        summary = model_manager.get_model_summary()
        print(f"    ✅ Model manager OK - Models: {summary.get('total_models')}")
        
        # Test service manager
        print("  Testing service manager...")
        from service_manager import get_service_manager
        service_manager = get_service_manager()
        services = service_manager.get_all_services_status()
        print(f"    ✅ Service manager OK - Services: {len(services)}")
        
        print("\n🎉 All functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Functionality error: {e}")
        return False

def main():
    """Main test function"""
    print("🏥 Medical AI System - Import Test")
    print("=" * 50)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed!")
        return False
    
    # Test basic functionality
    if not test_basic_functionality():
        print("\n❌ Functionality tests failed!")
        return False
    
    print("\n✅ All tests passed! System is ready to run.")
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
