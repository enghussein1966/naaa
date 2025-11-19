#!/usr/bin/env python3
"""
System Completeness Check Script
سكريبت التحقق من اكتمال النظام
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if file exists and return status"""
    exists = os.path.exists(file_path)
    status = "✅ موجود" if exists else "❌ مفقود"
    print(f"{status} {file_path} - {description}")
    return exists

def main():
    """Main function to check system completeness"""
    print("🔍 فحص اكتمال النظام...")
    print("Checking system completeness...")
    print("=" * 80)

    # Required Dockerfile files
    dockerfiles = [
        ("Dockerfile.gateway", "API Gateway"),
        ("Dockerfile.flask", "Flask Backend"),
        ("Dockerfile.ml", "ML Models Service"),
        ("Dockerfile.frontend", "Frontend"),
        ("Dockerfile.global_ai", "Global AI System"),
        ("Dockerfile.global_ai_web", "Global AI Web Interface"),
        ("Dockerfile.agi_medical", "AGI Medical System"),
        ("Dockerfile.agi_web", "AGI Web Interface"),
        ("Dockerfile.media_system", "Media System"),
        ("Dockerfile.media_web", "Media Web Interface"),
        ("Dockerfile.ai_platform", "AI Training Platform"),
        ("Dockerfile.ai_training_web", "AI Training Web Interface"),
        ("Dockerfile.celery", "Celery Worker")
    ]

    # Required application files
    app_files = [
        ("complete_global_ai_integration.py", "Global AI Integration"),
        ("global_ai_data_integration.py", "Global AI Data Integration"),
        ("global_ai_web_interface.py", "Global AI Web Interface"),
        ("agi_medical_system.py", "AGI Medical System"),
        ("agi_web_interface.py", "AGI Web Interface"),
        ("advanced_media_training_system.py", "Media Training System"),
        ("media_web_interface.py", "Media Web Interface"),
        ("advanced_ai_training_platform.py", "AI Training Platform"),
        ("ai_training_web_interface.py", "AI Training Web Interface"),
        ("api_gateway.py", "API Gateway"),
        ("config.py", "Configuration")
    ]

    # Required requirements files
    requirements_files = [
        ("requirements_global_ai.txt", "Global AI Requirements"),
        ("requirements_agi.txt", "AGI Requirements"),
        ("requirements_media.txt", "Media Requirements"),
        ("requirements_advanced.txt", "Advanced Requirements")
    ]

    # Required configuration files
    config_files = [
        ("docker-compose-global-ai.yml", "Docker Compose Global AI"),
        ("docker-compose.override.yml", "Docker Compose Override"),
        ("env.example", "Environment Variables Example"),
        ("nginx.conf", "Nginx Configuration"),
        ("prometheus.yml", "Prometheus Configuration"),
        ("init.sql", "Database Initialization")
    ]

    # Required test files
    test_files = [
        ("test_global_ai_system.py", "Global AI System Tests"),
        ("test_complete_agi_system.py", "AGI System Tests"),
        ("test_complete_integration.py", "Integration Tests")
    ]

    # Check all file categories
    all_files = [
        ("🐳 ملفات Dockerfile:", dockerfiles),
        ("📁 ملفات التطبيق:", app_files),
        ("📋 ملفات المتطلبات:", requirements_files),
        ("⚙️ ملفات التكوين:", config_files),
        ("🧪 ملفات الاختبار:", test_files)
    ]

    total_files = 0
    existing_files = 0

    for category_name, file_list in all_files:
        print(f"\n{category_name}")
        print("-" * 50)
        
        for file_path, description in file_list:
            total_files += 1
            if check_file_exists(file_path, description):
                existing_files += 1

    # Summary
    print("\n" + "=" * 80)
    print("📊 ملخص الفحص:")
    print("Check Summary:")
    print("=" * 80)
    
    print(f"إجمالي الملفات المطلوبة: {total_files}")
    print(f"الملفات الموجودة: {existing_files}")
    print(f"الملفات المفقودة: {total_files - existing_files}")
    
    completion_percentage = (existing_files / total_files) * 100
    print(f"نسبة الاكتمال: {completion_percentage:.1f}%")

    if existing_files == total_files:
        print("\n🎉 النظام مكتمل 100%!")
        print("🎉 System is 100% complete!")
        print("\n🚀 يمكن تشغيل النظام الآن:")
        print("🚀 System is ready to run:")
        print("   docker-compose -f docker-compose-global-ai.yml up -d")
        return True
    else:
        print("\n⚠️ النظام غير مكتمل")
        print("⚠️ System is incomplete")
        print(f"   الملفات المفقودة: {total_files - existing_files}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 