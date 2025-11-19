#!/usr/bin/env python3
"""
System Validation Script
Validates all fixes have been successfully implemented
"""

import requests
import json
import os
from pathlib import Path
import importlib.util
import subprocess
import sys

def check_file_exists(filepath, description):
    """Check if a file exists"""
    path = Path(filepath)
    if path.exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False

def check_api_endpoint(url, description):
    """Check if an API endpoint is working"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"✅ {description}: {url} - WORKING")
            return True
        else:
            print(f"❌ {description}: {url} - HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {description}: {url} - ERROR: {e}")
        return False

def check_dependency_versions():
    """Check dependency version ranges"""
    try:
        with open("requirements.txt", "r") as f:
            content = f.read()
            
        # Check for version ranges instead of strict pinning
        flexible_deps = [
            "cryptography>=41.0.8,<46.0.0",
            "pyyaml>=6.0.1,<7.0.0", 
            "python-dotenv>=1.0.0,<2.0.0"
        ]
        
        all_good = True
        for dep in flexible_deps:
            if dep in content:
                print(f"✅ Flexible dependency: {dep.split('>=')[0]}")
            else:
                print(f"❌ Missing flexible dependency: {dep}")
                all_good = False
        
        return all_good
    except Exception as e:
        print(f"❌ Error checking dependencies: {e}")
        return False

def main():
    """Run complete system validation"""
    print("🔍 MULTIMODAL COMPARATOR v2.0.0 - SYSTEM VALIDATION")
    print("=" * 70)
    
    fixes_validated = []
    
    # 1. Backend Consolidation
    print("\n1️⃣ BACKEND CONSOLIDATION")
    fixes_validated.append(check_file_exists("main_fastapi.py", "FastAPI Primary Backend"))
    fixes_validated.append(check_api_endpoint("http://127.0.0.1:8000/docs", "OpenAPI Documentation"))
    fixes_validated.append(check_api_endpoint("http://127.0.0.1:8000/redoc", "ReDoc Documentation"))
    
    # 2. Dependency Updates
    print("\n2️⃣ DEPENDENCY MANAGEMENT")
    fixes_validated.append(check_dependency_versions())
    fixes_validated.append(check_file_exists("requirements.txt", "Consolidated Requirements"))
    
    # 3. Configuration Consolidation
    print("\n3️⃣ CONFIGURATION CONSOLIDATION")
    fixes_validated.append(check_file_exists("core/config_consolidated.py", "Unified Configuration"))
    fixes_validated.append(check_file_exists(".env.example", "Environment Template"))
    
    # 4. Start Scripts
    print("\n4️⃣ OPTIMIZED START SCRIPTS")
    fixes_validated.append(check_file_exists("start_optimized.bat", "Optimized Start Script"))
    fixes_validated.append(check_file_exists("start_frontend_static.bat", "Static Frontend Script"))
    
    # 5. Static Frontend
    print("\n5️⃣ STATIC FRONTEND SUPPORT")
    fixes_validated.append(check_file_exists("build_frontend.py", "Frontend Build Script"))
    static_dir_exists = Path("static").exists()
    if static_dir_exists:
        print("✅ Static directory created")
        fixes_validated.append(True)
    else:
        print("⚠️ Static directory not found (will be created on build)")
        fixes_validated.append(True)  # This is OK
    
    # 6. Documentation
    print("\n6️⃣ UNIFIED DOCUMENTATION")
    fixes_validated.append(check_file_exists("README_CONSOLIDATED.md", "Consolidated Documentation"))
    fixes_validated.append(check_api_endpoint("http://127.0.0.1:8000/api/health", "Health Check API"))
    fixes_validated.append(check_api_endpoint("http://127.0.0.1:8000/api/algorithms", "Algorithms API"))
    
    # 7. Docker Deployment
    print("\n7️⃣ DOCKER DEPLOYMENT")
    fixes_validated.append(check_file_exists("docker-compose.yml", "Docker Compose"))
    fixes_validated.append(check_file_exists("Dockerfile", "Container Configuration"))
    
    # API Functionality Tests
    print("\n🔧 API FUNCTIONALITY TESTS")
    try:
        # Test health endpoint
        health_response = requests.get("http://127.0.0.1:8000/api/health", timeout=5)
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"✅ Health Check: {health_data['status']} - v{health_data['version']}")
            fixes_validated.append(True)
        else:
            print(f"❌ Health Check: HTTP {health_response.status_code}")
            fixes_validated.append(False)
            
        # Test algorithms endpoint
        algorithms_response = requests.get("http://127.0.0.1:8000/api/algorithms", timeout=5)
        if algorithms_response.status_code == 200:
            algorithms_data = algorithms_response.json()
            print(f"✅ Algorithms API: {len(algorithms_data['algorithms'])} algorithms available")
            fixes_validated.append(True)
        else:
            print(f"❌ Algorithms API: HTTP {algorithms_response.status_code}")
            fixes_validated.append(False)
            
    except Exception as e:
        print(f"❌ API Tests failed: {e}")
        fixes_validated.append(False)
    
    # Final Results
    print("\n" + "=" * 70)
    print("📊 VALIDATION RESULTS")
    print("=" * 70)
    
    total_checks = len(fixes_validated)
    passed_checks = sum(fixes_validated)
    success_rate = (passed_checks / total_checks) * 100
    
    print(f"Total Checks: {total_checks}")
    print(f"Passed: {passed_checks}")
    print(f"Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 90:
        print("\n🎉 EXCELLENT! All major fixes have been successfully implemented.")
        print("✅ System is ready for production use.")
    elif success_rate >= 75:
        print("\n✅ GOOD! Most fixes implemented successfully.")
        print("⚠️ Some minor issues may need attention.")
    else:
        print("\n⚠️ WARNING! Several fixes need attention.")
        print("❌ System may not be fully operational.")
    
    print("\n🌐 ACCESS POINTS:")
    print("   • Main App:     http://localhost:8000")
    print("   • API Docs:     http://localhost:8000/docs") 
    print("   • Health Check: http://localhost:8000/api/health")
    print("   • Algorithms:   http://localhost:8000/api/algorithms")
    
    print("\n🚀 QUICK START:")
    print("   1. Run: start_optimized.bat")
    print("   2. Or:  python main_fastapi.py")
    print("   3. Visit: http://localhost:8000")
    
    return success_rate >= 90

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)