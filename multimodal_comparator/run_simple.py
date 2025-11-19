#!/usr/bin/env python3
"""
Simple Runner for Medical AI System
مشغل بسيط لنظام الذكاء الاصطناعي الطبي
"""

import os
import sys
import time
from pathlib import Path

def main():
    """Main function"""
    print("🏥 Medical AI System - Simple Runner")
    print("=" * 50)
    
    # Add project root to path
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    
    print("🔍 Testing system components...")
    
    try:
        # Test config manager
        print("  Testing config manager...")
        from config_manager import get_config_manager
        config = get_config_manager()
        print("    ✅ Config manager OK")
        
        # Test data manager
        print("  Testing data manager...")
        from data_manager import get_data_manager
        data_manager = get_data_manager()
        print("    ✅ Data manager OK")
        
        # Test model manager
        print("  Testing model manager...")
        from model_manager import get_model_manager
        model_manager = get_model_manager()
        print("    ✅ Model manager OK")
        
        # Test service manager
        print("  Testing service manager...")
        from service_manager import get_service_manager
        service_manager = get_service_manager()
        print("    ✅ Service manager OK")
        
        # Test auth system
        print("  Testing auth system...")
        from utils.auth import get_security_manager
        auth_manager = get_security_manager()
        print("    ✅ Auth system OK")
        
        # Test logger
        print("  Testing logger...")
        from utils.logger import get_logger
        logger = get_logger('test')
        print("    ✅ Logger OK")
        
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
        
        print("\n✅ System is ready!")
        print("\n💡 Available commands:")
        print("   python complete_system_integration_final.py")
        print("   python run_complete_system.py --mode interactive")
        print("   python run_backend_only.py")
        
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
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
