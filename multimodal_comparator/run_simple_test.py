#!/usr/bin/env python3
"""
Simple Test Runner for Medical AI System
مشغل الاختبار البسيط لنظام الذكاء الاصطناعي الطبي
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main function"""
    print("🏥 Medical AI System - Simple Test")
    print("=" * 50)
    
    try:
        # Test basic imports
        print("🔍 Testing basic imports...")
        
        # Test config
        from config_manager import get_config_manager
        config = get_config_manager()
        print("  ✅ Config manager loaded")
        
        # Test data manager
        from data_manager import get_data_manager
        data_manager = get_data_manager()
        print("  ✅ Data manager loaded")
        
        # Test model manager
        from model_manager import get_model_manager
        model_manager = get_model_manager()
        print("  ✅ Model manager loaded")
        
        # Test service manager
        from service_manager import get_service_manager
        service_manager = get_service_manager()
        print("  ✅ Service manager loaded")
        
        # Test utils
        from utils.auth import get_security_manager
        auth_manager = get_security_manager()
        print("  ✅ Auth manager loaded")
        
        from utils.logger import get_logger
        logger = get_logger('test')
        print("  ✅ Logger loaded")
        
        print("\n🎉 All components loaded successfully!")
        
        # Show system info
        print("\n📊 System Information:")
        config_summary = config.get_config_summary()
        print(f"  Database Type: {config_summary.get('database_type')}")
        print(f"  API Port: {config_summary.get('api_port')}")
        print(f"  Security Enabled: {config_summary.get('security_enabled')}")
        
        data_sources = data_manager.get_all_data_sources()
        print(f"  Data Sources: {len(data_sources)}")
        
        model_summary = model_manager.get_model_summary()
        print(f"  Total Models: {model_summary.get('total_models')}")
        
        services = service_manager.get_all_services_status()
        print(f"  Services Configured: {len(services)}")
        
        print("\n✅ System is ready to run!")
        print("\n💡 To run the complete system:")
        print("   python complete_system_integration_final.py")
        print("   python run_complete_system.py --mode interactive --start-services")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("\n🔧 Try installing requirements:")
        print("   pip install -r requirements_complete.txt")
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
