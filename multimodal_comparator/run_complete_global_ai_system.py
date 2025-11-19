
"""
Run Complete Global AI Integration System
تشغيل نظام الذكاء الاصطناعي العالمية المتكامل الكامل
"""

import os
import sys
import subprocess
import time
import threading
import signal
import requests
import json
from pathlib import Path

def print_banner():
    """Print system banner"""
    banner = """
    🌍 نظام الذكاء الاصطناعي العالمية المتكامل الكامل النهائي
    Final Complete Global AI Integration System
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

def check_system_requirements():
    """Check system requirements"""
    print("🔍 فحص متطلبات النظام...")
    print("Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ مطلوب")
        print("❌ Python 3.8+ required")
        return False
    
    # Check required files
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
        print("❌ الملفات المفقودة:")
        print("❌ Missing files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ جميع المتطلبات متوفرة")
    print("✅ All requirements available")
    return True

def install_dependencies():
    """Install dependencies"""
    print("📦 تثبيت المتطلبات...")
    print("Installing dependencies...")
    
    try:
        # Install global AI requirements
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_global_ai.txt'], 
                      check=True, capture_output=True)
        
        # Install other requirements if they exist
        for req_file in ['requirements_agi.txt', 'requirements_advanced.txt', 'requirements_media.txt']:
            if Path(req_file).exists():
                subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', req_file], 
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
    print("📁 إنشاء المجلدات المطلوبة...")
    print("Creating required directories...")
    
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
    
    print("✅ تم إنشاء المجلدات")
    print("✅ Directories created")

def start_service(service_name, command, port, cwd=None):
    """Start a service"""
    try:
        print(f"🚀 تشغيل {service_name}...")
        print(f"🚀 Starting {service_name}...")
        
        process = subprocess.Popen(
            command,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True
        )
        
        # Wait a bit for service to start
        time.sleep(3)
        
        # Check if service is running
        try:
            response = requests.get(f'http://localhost:{port}/health', timeout=5)
            if response.status_code == 200:
                print(f"✅ {service_name} يعمل على المنفذ {port}")
                print(f"✅ {service_name} running on port {port}")
                return process
        except:
            pass
        
        print(f"⚠️ {service_name} بدأ التشغيل")
        print(f"⚠️ {service_name} started")
        return process
        
    except Exception as e:
        print(f"❌ خطأ في تشغيل {service_name}: {e}")
        print(f"❌ Error starting {service_name}: {e}")
        return None

def start_all_services():
    """Start all services"""
    print("🚀 بدء تشغيل جميع الخدمات...")
    print("Starting all services...")
    
    services = [
        # Main services
        ('Main Application', 'python app.py', 8080),
        ('API Gateway', 'python api_gateway.py', 8081),
        ('ML Models Service', 'python ml_models_service.py', 5001),
        
        # AGI System
        ('AGI Medical System', 'python agi_medical_system.py', 5008),
        ('AGI Web Interface', 'python agi_web_interface.py', 5009),
        
        # Global AI System
        ('Global AI System', 'python global_ai_data_integration.py', 5010),
        ('Global AI Web Interface', 'python global_ai_web_interface.py', 5011),
        
        # Media System
        ('Media Training System', 'python advanced_media_training_system.py', 5004),
        ('Media Web Interface', 'python media_web_interface.py', 5005),
        
        # AI Platform
        ('AI Training Platform', 'python advanced_ai_training_platform.py', 5006),
        ('AI Training Web Interface', 'python ai_training_web_interface.py', 5007),
    ]
    
    processes = []
    
    for service_name, command, port in services:
        process = start_service(service_name, command, port)
        if process:
            processes.append((process, service_name, port))
        time.sleep(2)
    
    return processes

def start_react_frontend():
    """Start React frontend"""
    if Path('my-app/package.json').exists():
        print("🚀 تشغيل تطبيق React...")
        print("Starting React application...")
        
        try:
            process = subprocess.Popen(
                'npm start',
                cwd='my-app',
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True
            )
            
            time.sleep(5)
            print("✅ تطبيق React يعمل على المنفذ 3000")
            print("✅ React app running on port 3000")
            return process
            
        except Exception as e:
            print(f"❌ خطأ في تشغيل React: {e}")
            print(f"❌ Error starting React: {e}")
            return None
    else:
        print("⚠️ تطبيق React غير موجود")
        print("⚠️ React app not found")
        return None

def show_system_info():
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
        ("🌐 واجهة التكامل العالمي", "http://localhost:5011"),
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

def test_system():
    """Test system functionality"""
    print("🧪 اختبار النظام...")
    print("Testing system...")
    
    try:
        # Test main endpoints
        endpoints = [
            ('Main System', 'http://localhost:8080/health'),
            ('AGI System', 'http://localhost:5008/agi/health'),
            ('Global AI System', 'http://localhost:5010/api/health'),
            ('Media System', 'http://localhost:5004/media/health'),
            ('AI Platform', 'http://localhost:5006/ai/health')
        ]
        
        results = []
        for name, url in endpoints:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ {name} - نجح")
                    results.append(True)
                else:
                    print(f"❌ {name} - فشل")
                    results.append(False)
            except:
                print(f"❌ {name} - خطأ")
                results.append(False)
        
        passed = sum(results)
        total = len(results)
        
        print(f"\n📊 نتائج الاختبار: {passed}/{total}")
        print(f"📊 Test Results: {passed}/{total}")
        
        if passed == total:
            print("🎉 جميع الاختبارات نجحت!")
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️ بعض الاختبارات فشلت")
            print("⚠️ Some tests failed")
            return False
            
    except Exception as e:
        print(f"❌ خطأ في الاختبار: {e}")
        print(f"❌ Test error: {e}")
        return False

def cleanup(processes, react_process):
    """Cleanup processes"""
    print("\n🛑 جاري إيقاف جميع الخدمات...")
    print("🛑 Shutting down all services...")
    
    # Stop all processes
    for process, name, port in processes:
        try:
            process.terminate()
            process.wait(timeout=5)
            print(f"✅ تم إيقاف {name}")
        except:
            try:
                process.kill()
                print(f"✅ تم إيقاف {name} بالقوة")
            except:
                pass
    
    # Stop React process
    if react_process:
        try:
            react_process.terminate()
            react_process.wait(timeout=5)
            print("✅ تم إيقاف React")
        except:
            try:
                react_process.kill()
                print("✅ تم إيقاف React بالقوة")
            except:
                pass
    
    print("✅ تم إيقاف جميع الخدمات")
    print("✅ All services stopped")

def signal_handler(signum, frame):
    """Handle interrupt signal"""
    print("\n🛑 تم استلام إشارة الإيقاف")
    print("🛑 Stop signal received")
    sys.exit(0)

def main():
    """Main function"""
    print_banner()
    
    # Check requirements
    if not check_system_requirements():
        print("❌ فشل في فحص المتطلبات")
        print("❌ Failed to check requirements")
        return
    
    # Install dependencies
    if not install_dependencies():
        print("❌ فشل في تثبيت المتطلبات")
        print("❌ Failed to install dependencies")
        return
    
    # Create directories
    create_directories()
    
    # Start all services
    processes = start_all_services()
    
    # Start React frontend
    react_process = start_react_frontend()
    
    # Show system info
    show_system_info()
    
    # Test system
    test_system()
    
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    print("\n💡 النظام يعمل الآن! استخدم 'Ctrl+C' للإيقاف")
    print("💡 System is now running! Use 'Ctrl+C' to stop")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        cleanup(processes, react_process)

if __name__ == "__main__":
    main() 