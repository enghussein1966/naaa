"""
Debug imports to find the exact issue
"""

import sys
import traceback

def test_import(module_name, import_statement):
    try:
        print(f"Testing: {import_statement}")
        exec(import_statement)
        print(f"✅ {module_name} imported successfully")
        return True
    except Exception as e:
        print(f"❌ Error in {module_name}: {e}")
        print(f"Full traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔍 Debug Import Testing")
    print("=" * 40)
    
    # Test PyQt6
    test_import("PyQt6", "from PyQt6.QtWidgets import QApplication")
    
    # Test database models step by step
    test_import("SQLAlchemy Base", "from sqlalchemy.orm import DeclarativeBase")
    test_import("Simple Models", "from database.models_simple import MediaItem")
    
    print("\nDone!")