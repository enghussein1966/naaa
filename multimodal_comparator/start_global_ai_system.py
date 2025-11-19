#!/usr/bin/env python3
"""
Quick Start Global AI Integration System
تشغيل سريع لنظام الذكاء الاصطناعي العالمية المتكامل
"""

import os
import sys
import subprocess
import time
import threading
import requests
import json
from pathlib import Path

def print_banner():
    """Print system banner"""
    banner = """
    🌍 نظام الذكاء الاصطناعي العالمية المتكامل الكامل
    Complete Global AI Integration System
    ================================================
    
    🤖 10 ميزات AGI متقدمة | 10 Advanced AGI Features
    🌐 تكامل عالمي | Global AI Integration
    🏥 بيانات طبية شاملة | Comprehensive Medical Data
    🔄 تدريب تلقائي | Automatic Training
    💳 نظام اشتراكات | Subscription System
    👨‍💼 لوحة إدارة | Admin Dashboard
    
    ================================================
    """
    print(banner)

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'global_ai_data_integration.py',
        'global_ai_web_interface.py',
        'complete_global_ai_integration.py',
        'agi_medical_system.py',
        'agi_web_interface.py',
        'advanced_media_training_system.py',
        'media_web_interface.py',
        'advanced_ai_training_platform.py',
        'ai_training_web_interface.py',
        'app.py',
        'api_gateway.py',
        'ml_models_service.py',
        'requirements_global_ai.txt'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print("❌ الملفات المفقودة | Missing files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ جميع الملفات المطلوبة موجودة")
    print("✅ All required files exist")
    return True

def install_dependencies():
    """Install system dependencies"""
    print("📦 تثبيت المتطلبات...")
    print("Installing dependencies...")
    
    try:
        # Install global AI requirements
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_global_ai.txt'], 
                      check=True, capture_output=True)
        
        # Install AGI requirements
        if Path('requirements_agi.txt').exists():
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_agi.txt'], 
                          check=True, capture_output=True)
        
        # Install advanced requirements
        if Path('requirements_advanced.txt').exists():
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_advanced.txt'], 
                          check=True, capture_output=True)
        
        # Install media requirements
        if Path('requirements_media.txt').exists():
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_media.txt'], 
                          check=True, capture_output=True)
        
        print("✅ تم تثبيت المتطلبات بنجاح")
        print("✅ Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في تثبيت المتطلبات: {e}")
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = [
        'logs',
        'data',
        'models',
        'uploads',
        'exports',
        'temp',
        'cache',
        'agi/patients',
        'agi/digital_twins',
        'agi/diagnoses',
        'media/images',
        'media/audio',
        'media/video',
        'media/documents',
        'training_data',
        'global_ai_data',
        'templates'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ تم إنشاء المجلدات المطلوبة")
    print("✅ Required directories created")

def start_complete_global_ai_system():
    """Start the complete global AI system"""
    print("🚀 بدء تشغيل النظام الكامل...")
    print("Starting complete system...")
    
    try:
        # Start the complete system
        subprocess.run([sys.executable, 'complete_global_ai_integration.py'], 
                      check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في تشغيل النظام: {e}")
        print(f"❌ Error starting system: {e}")
        return False
    
    return True

def start_individual_services():
    """Start individual services"""
    print("🚀 بدء تشغيل الخدمات الفردية...")
    print("Starting individual services...")
    
    services = [
        ('app.py', 'Main Application', 8080),
        ('api_gateway.py', 'API Gateway', 8081),
        ('ml_models_service.py', 'ML Models Service', 5001),
        ('agi_medical_system.py', 'AGI Medical System', 5008),
        ('agi_web_interface.py', 'AGI Web Interface', 5009),
        ('global_ai_web_interface.py', 'Global AI Web Interface', 5010),
        ('advanced_media_training_system.py', 'Media Training System', 5004),
        ('media_web_interface.py', 'Media Web Interface', 5005),
        ('advanced_ai_training_platform.py', 'AI Training Platform', 5006),
        ('ai_training_web_interface.py', 'AI Training Web Interface', 5007)
    ]
    
    processes = []
    
    for service_file, service_name, port in services:
        if Path(service_file).exists():
            print(f"   🚀 تشغيل {service_name}...")
            print(f"   🚀 Starting {service_name}...")
            
            try:
                process = subprocess.Popen([sys.executable, service_file], 
                                         stdout=subprocess.PIPE, 
                                         stderr=subprocess.PIPE)
                processes.append((process, service_name, port))
                time.sleep(2)  # Wait between services
            except Exception as e:
                print(f"   ❌ خطأ في تشغيل {service_name}: {e}")
                print(f"   ❌ Error starting {service_name}: {e}")
    
    return processes

def start_react_frontend():
    """Start React frontend"""
    if Path('my-app/package.json').exists():
        print("🚀 تشغيل تطبيق React...")
        print("Starting React application...")
        
        try:
            process = subprocess.Popen(['npm', 'start'], 
                                     cwd='my-app',
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE)
            return process
        except Exception as e:
            print(f"❌ خطأ في تشغيل React: {e}")
            print(f"❌ Error starting React: {e}")
            return None
    else:
        print("⚠️ تطبيق React غير موجود")
        print("⚠️ React app not found")
        return None

def show_global_ai_system_info():
    """Show system information"""
    print("\n" + "="*80)
    print("🌍 معلومات نظام الذكاء الاصطناعي العالمية المتكامل")
    print("Global AI Integration System Information")
    print("="*80)
    
    print("\n🌐 الوصول للنظام | System Access:")
    print("-" * 50)
    
    urls = [
        ("🏥 النظام الرئيسي", "http://localhost:8080"),
        ("🤖 نظام AGI", "http://localhost:5008"),
        ("🌐 واجهة AGI الويب", "http://localhost:5009"),
        ("🌍 نظام التكامل العالمي", "http://localhost:5010"),
        ("📱 واجهة الوسائط", "http://localhost:5005"),
        ("🤖 واجهة تدريب الذكاء الاصطناعي", "http://localhost:5007"),
        ("🎨 تطبيق React", "http://localhost:3000"),
        ("🏥 النظام السريري", "http://localhost:8000")
    ]
    
    for name, url in urls:
        print(f"🔗 {name}: {url}")
    
    print("\n🤖 ميزات AGI المتقدمة | Advanced AGI Features:")
    print("-" * 50)
    agi_features = [
        "تشخيص الأمراض النادرة | Rare Disease Diagnosis",
        "تحليل الدم عبر الصور | Image-based Blood Analysis",
        "المساعد الطبي الصوتي | Voice Medical Assistant",
        "تحليل البول عبر الكاميرا | Camera-based Urinalysis",
        "التوأم الرقمي للمريض | Digital Patient Twin",
        "كشف السرطان من النفس | Breath-based Cancer Detection",
        "توقع فشل الأعضاء | Organ Failure Prediction",
        "مؤشر الاستقرار العقلي | Mental Stability Index",
        "تقارير الأشعة الآلية | Automated Radiology Reports",
        "تحليل الحمض النووي | DNA Analysis"
    ]
    
    for i, feature in enumerate(agi_features, 1):
        print(f"{i:2d}. {feature}")
    
    print("\n🌍 ميزات الذكاء الاصطناعي العالمية | Global AI Features:")
    print("-" * 50)
    global_features = [
        "ربط مع OpenAI GPT-4 | OpenAI GPT-4 Integration",
        "ربط مع Anthropic Claude | Anthropic Claude Integration",
        "ربط مع Google AI | Google AI Integration",
        "وصول لـ PubMed | PubMed Access",
        "وصول لـ WHO | WHO Access",
        "وصول لـ bioRxiv | bioRxiv Access",
        "تدريب تلقائي | Automatic Training",
        "مزامنة يومية | Daily Synchronization",
        "إدارة الاشتراكات | Subscription Management",
        "لوحة إدارية | Admin Dashboard"
    ]
    
    for i, feature in enumerate(global_features, 1):
        print(f"{i:2d}. {feature}")
    
    print("\n💳 خطط الاشتراك | Subscription Plans:")
    print("-" * 50)
    plans = [
        ("Free", "$0", "10 استعلام يومي | 10 daily queries"),
        ("Basic", "$29", "100 استعلام يومي + بيانات طبية | 100 daily queries + medical data"),
        ("Premium", "$99", "1000 استعلام يومي + تدريب تلقائي | 1000 daily queries + auto training"),
        ("Enterprise", "$299", "استعلامات غير محدودة + ميزات إدارية | Unlimited queries + admin features")
    ]
    
    for plan, price, features in plans:
        print(f"📋 {plan}: {price} - {features}")
    
    print("\n👨‍💼 لوحة الإدارة | Admin Dashboard:")
    print("-" * 50)
    print("🔗 http://localhost:5010/admin/dashboard")
    print("👤 المستخدم: admin@globalai.com")
    print("🔑 كلمة المرور: admin123")
    print("👤 User: admin@globalai.com")
    print("🔑 Password: admin123")
    
    print("\n" + "="*80)

def test_global_ai_features():
    """Test global AI features"""
    print("🧪 اختبار ميزات النظام...")
    print("Testing system features...")
    
    tests = [
        ("AGI System", "http://localhost:5008/agi/health"),
        ("Global AI Web", "http://localhost:5010/api/health"),
        ("Media System", "http://localhost:5004/media/health"),
        ("AI Platform", "http://localhost:5006/ai/health"),
        ("Main System", "http://localhost:8080/health")
    ]
    
    results = []
    
    for test_name, url in tests:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {test_name} - نجح")
                results.append(True)
            else:
                print(f"❌ {test_name} - فشل (Status: {response.status_code})")
                results.append(False)
        except Exception as e:
            print(f"❌ {test_name} - خطأ: {e}")
            results.append(False)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\n📊 نتائج الاختبارات | Test Results:")
    print(f"✅ نجح: {passed}/{total}")
    print(f"❌ فشل: {total - passed}/{total}")
    
    if passed == total:
        print("🎉 جميع الاختبارات نجحت!")
        print("🎉 All tests passed!")
        return True
    else:
        print("⚠️ بعض الاختبارات فشلت")
        print("⚠️ Some tests failed")
        return False

def main():
    """Main function"""
    print_banner()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == 'check':
            check_requirements()
            return
        elif command == 'install':
            install_dependencies()
            return
        elif command == 'test':
            test_global_ai_features()
            return
        elif command == 'info':
            show_global_ai_system_info()
            return
        elif command == 'complete':
            if not check_requirements():
                return
            if not install_dependencies():
                return
            create_directories()
            start_complete_global_ai_system()
            return
        elif command == 'individual':
            if not check_requirements():
                return
            if not install_dependencies():
                return
            create_directories()
            processes = start_individual_services()
            react_process = start_react_frontend()
            
            show_global_ai_system_info()
            
            print("\n💡 استخدم 'Ctrl+C' لإيقاف جميع الخدمات.")
            print("💡 Use 'Ctrl+C' to stop all services.")
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 جاري إيقاف جميع الخدمات...")
                print("🛑 Shutting down all services...")
                
                for process, name, port in processes:
                    process.terminate()
                
                if react_process:
                    react_process.terminate()
                
                print("✅ تم إيقاف جميع الخدمات.")
                print("✅ All services stopped.")
            return
        else:
            print("❌ أمر غير معروف. استخدم --help للمساعدة")
            print("❌ Unknown command. Use --help for help")
            return
    
    # Default behavior - show help
    print("""
استخدام: python start_global_ai_system.py [خيارات]
Usage: python start_global_ai_system.py [options]

خيارات:
Options:
  check          التحقق من المتطلبات
  install        تثبيت المتطلبات
  test           اختبار النظام
  info           عرض معلومات النظام
  complete       تشغيل النظام الكامل
  individual     تشغيل الخدمات الفردية
  --help         عرض هذه الرسالة

Examples:
  python start_global_ai_system.py check
  python start_global_ai_system.py install
  python start_global_ai_system.py complete
  python start_global_ai_system.py individual
    """)

if __name__ == "__main__":
    main() 