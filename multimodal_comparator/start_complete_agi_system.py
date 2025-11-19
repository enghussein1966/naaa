#!/usr/bin/env python3
"""
Complete AGI Medical System Startup
تشغيل نظام الذكاء الاصطناعي العام الطبي الكامل
"""

import os
import sys
import subprocess
import threading
import time
import signal
import argparse
from pathlib import Path

def print_banner():
    """Print complete system banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    🤖 نظام الذكاء الاصطناعي العام الطبي الكامل 🤖          ║
    ║    Complete AGI Medical System                              ║
    ║                                                              ║
    ║    🚀 تشغيل جميع الأنظمة | Start All Systems                ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_system_requirements():
    """Check all system requirements"""
    print("🔍 فحص متطلبات النظام الكامل...")
    print("Checking complete system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ مطلوب")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check required files
    required_files = [
        'agi_medical_system.py',
        'agi_web_interface.py',
        'complete_agi_integration.py',
        'advanced_media_training_system.py',
        'media_web_interface.py',
        'advanced_ai_training_platform.py',
        'ai_training_web_interface.py',
        'app.py',
        'api_gateway.py',
        'ml_models_service.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ ملفات مفقودة: {missing_files}")
        return False
    
    print("✅ جميع الملفات المطلوبة موجودة")
    return True

def install_all_dependencies():
    """Install all system dependencies"""
    print("📦 تثبيت جميع المتطلبات...")
    print("Installing all dependencies...")
    
    try:
        # Install all requirements files
        requirements_files = [
            'requirements_agi.txt',
            'requirements_advanced.txt',
            'requirements_media.txt',
            'requirements_backend.txt',
            'requirements_integrated.txt'
        ]
        
        for req_file in requirements_files:
            if Path(req_file).exists():
                print(f"📦 تثبيت {req_file}...")
                subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', req_file], check=True)
        
        # Install Node.js dependencies for React app
        if Path('my-app/package.json').exists():
            print("📦 تثبيت متطلبات React...")
            subprocess.run(['npm', 'install'], cwd='my-app', check=True)
        
        print("✅ تم تثبيت جميع المتطلبات بنجاح")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ فشل في تثبيت المتطلبات: {e}")
        return False

def create_all_directories():
    """Create all necessary directories"""
    print("📁 إنشاء جميع المجلدات المطلوبة...")
    print("Creating all required directories...")
    
    directories = [
        # AGI directories
        'agi/patients', 'agi/digital_twins', 'agi/diagnoses',
        'agi/rare_diseases', 'agi/blood_analysis', 'agi/voice_data',
        'agi/urinalysis', 'agi/breath_analysis', 'agi/organ_predictions',
        'agi/mental_health', 'agi/radiology', 'agi/dna_analysis',
        
        # Media directories
        'media/images', 'media/audio', 'media/video', 'media/documents',
        'media/conversations', 'media/camera', 'media/temp',
        
        # Training directories
        'training_data/images', 'training_data/audio', 'training_data/video',
        'training_data/text', 'training_data/documents',
        
        # Model directories
        'models/text_models', 'models/image_models', 'models/audio_models',
        'models/multimodal_models', 'models/agi_models',
        
        # System directories
        'logs', 'exports', 'uploads', 'temp', 'cache'
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print("✅ تم إنشاء جميع المجلدات")

def start_backend_services():
    """Start all backend services"""
    print("🔧 تشغيل خدمات الخلفية...")
    print("Starting backend services...")
    
    services = {
        'api_gateway': 'api_gateway.py',
        'flask_backend': 'app.py',
        'ml_models': 'ml_models_service.py',
        'clinical_system': 'clinical_system/app.py'
    }
    
    processes = {}
    
    try:
        for service_name, script in services.items():
            print(f"🔄 بدء {service_name}...")
            
            if service_name == 'clinical_system':
                process = subprocess.Popen([sys.executable, script], 
                                         cwd='clinical_system',
                                         stdout=subprocess.PIPE, 
                                         stderr=subprocess.PIPE)
            else:
                process = subprocess.Popen([sys.executable, script], 
                                         stdout=subprocess.PIPE, 
                                         stderr=subprocess.PIPE)
            
            processes[service_name] = process
            time.sleep(3)  # Wait for service to start
        
        print("✅ تم تشغيل خدمات الخلفية")
        return processes
        
    except Exception as e:
        print(f"❌ خطأ في تشغيل خدمات الخلفية: {e}")
        return {}

def start_agi_services():
    """Start AGI services"""
    print("🤖 تشغيل خدمات AGI...")
    print("Starting AGI services...")
    
    services = {
        'agi_system': 'agi_medical_system.py',
        'agi_web': 'agi_web_interface.py',
        'media_system': 'advanced_media_training_system.py',
        'media_web': 'media_web_interface.py',
        'ai_platform': 'advanced_ai_training_platform.py',
        'ai_web': 'ai_training_web_interface.py'
    }
    
    processes = {}
    
    try:
        for service_name, script in services.items():
            print(f"🔄 بدء {service_name}...")
            
            process = subprocess.Popen([sys.executable, script], 
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE)
            processes[service_name] = process
            time.sleep(2)  # Wait for service to start
        
        print("✅ تم تشغيل خدمات AGI")
        return processes
        
    except Exception as e:
        print(f"❌ خطأ في تشغيل خدمات AGI: {e}")
        return {}

def start_frontend():
    """Start React frontend"""
    print("🎨 تشغيل الواجهة الأمامية...")
    print("Starting frontend...")
    
    try:
        if Path('my-app/package.json').exists():
            process = subprocess.Popen(['npm', 'start'], 
                                     cwd='my-app',
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE)
            print("✅ تم تشغيل الواجهة الأمامية")
            return process
        else:
            print("⚠️ مجلد React غير موجود")
            return None
            
    except Exception as e:
        print(f"❌ خطأ في تشغيل الواجهة الأمامية: {e}")
        return None

def show_system_info():
    """Show complete system information"""
    print("📊 معلومات النظام الكامل:")
    print("Complete System Information:")
    print("=" * 60)
    
    info = {
        "🏥 النظام الرئيسي": "http://localhost:8080",
        "🤖 نظام AGI": "http://localhost:5008",
        "🌐 واجهة AGI الويب": "http://localhost:5009",
        "📱 واجهة الوسائط": "http://localhost:5005",
        "🤖 واجهة تدريب الذكاء الاصطناعي": "http://localhost:5007",
        "🔧 API الوسائط": "http://localhost:5004",
        "🧠 API الذكاء الاصطناعي": "http://localhost:5006",
        "🎨 تطبيق React": "http://localhost:3000",
        "🏥 النظام السريري": "http://localhost:8000",
        "📊 Grafana": "http://localhost:3001"
    }
    
    for service, url in info.items():
        print(f"{service}: {url}")
    
    print("\n🤖 ميزات AGI المتقدمة:")
    print("Advanced AGI Features:")
    print("- تشخيص الأمراض النادرة | Rare Disease Diagnosis")
    print("- تحليل الدم عبر الصور | Image-based Blood Analysis")
    print("- المساعد الطبي الصوتي | Voice Medical Assistant")
    print("- تحليل البول عبر الكاميرا | Camera-based Urinalysis")
    print("- التوأم الرقمي للمريض | Digital Patient Twin")
    print("- كشف السرطان من النفس | Breath-based Cancer Detection")
    print("- توقع فشل الأعضاء | Organ Failure Prediction")
    print("- مؤشر الاستقرار العقلي | Mental Stability Index")
    print("- تقارير الأشعة الآلية | Automated Radiology Reports")
    print("- تحليل الحمض النووي | DNA Analysis")
    print("- التشخيص الشامل | Comprehensive Diagnosis")

def test_all_services():
    """Test all services"""
    print("🧪 اختبار جميع الخدمات...")
    print("Testing all services...")
    
    try:
        import requests
        
        services_to_test = [
            ('http://localhost:8080/api/health', 'API Gateway'),
            ('http://localhost:5008/agi/health', 'AGI System'),
            ('http://localhost:5009/api/health', 'AGI Web'),
            ('http://localhost:5004/media/health', 'Media System'),
            ('http://localhost:5005/api/health', 'Media Web'),
            ('http://localhost:5006/ai/health', 'AI Platform'),
            ('http://localhost:5007/api/health', 'AI Web'),
            ('http://localhost:8000/health', 'Clinical System')
        ]
        
        all_working = True
        
        for url, service_name in services_to_test:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ {service_name} يعمل")
                else:
                    print(f"❌ {service_name} لا يعمل")
                    all_working = False
            except:
                print(f"❌ {service_name} لا يعمل")
                all_working = False
        
        if all_working:
            print("🎉 جميع الخدمات تعمل بشكل صحيح!")
        else:
            print("⚠️ بعض الخدمات لا تعمل")
        
        return all_working
        
    except Exception as e:
        print(f"❌ فشل في اختبار الخدمات: {e}")
        return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Complete AGI Medical System Startup')
    parser.add_argument('--mode', choices=['all', 'backend', 'agi', 'frontend', 'test'], 
                       default='all', help='Startup mode')
    parser.add_argument('--no-install', action='store_true', 
                       help='Skip dependency installation')
    parser.add_argument('--docker', action='store_true', 
                       help='Use Docker Compose')
    
    args = parser.parse_args()
    
    print_banner()
    
    # Check requirements
    if not check_system_requirements():
        print("❌ فشل في فحص المتطلبات")
        return 1
    
    # Install dependencies if needed
    if not args.no_install:
        if not install_all_dependencies():
            print("❌ فشل في تثبيت المتطلبات")
            return 1
    
    # Create directories
    create_all_directories()
    
    if args.docker:
        print("🐳 تشغيل النظام باستخدام Docker...")
        try:
            subprocess.run(['docker-compose', '-f', 'docker-compose-agi.yml', 'up', '-d'], check=True)
            print("✅ تم تشغيل النظام باستخدام Docker")
            show_system_info()
            return 0
        except subprocess.CalledProcessError as e:
            print(f"❌ فشل في تشغيل Docker: {e}")
            return 1
    
    if args.mode == 'test':
        success = test_all_services()
        if success:
            show_system_info()
            return 0
        else:
            return 1
    
    # Start services based on mode
    backend_processes = {}
    agi_processes = {}
    frontend_process = None
    
    if args.mode in ['all', 'backend']:
        backend_processes = start_backend_services()
    
    if args.mode in ['all', 'agi']:
        agi_processes = start_agi_services()
    
    if args.mode in ['all', 'frontend']:
        frontend_process = start_frontend()
    
    # Show system info
    show_system_info()
    
    # Keep running
    try:
        while True:
            time.sleep(10)
            print("🔄 النظام يعمل...")
    except KeyboardInterrupt:
        print("\n🛑 إيقاف النظام...")
        print("Stopping system...")
        
        # Stop all processes
        for service_name, process in backend_processes.items():
            process.terminate()
            process.wait()
            print(f"✅ تم إيقاف {service_name}")
        
        for service_name, process in agi_processes.items():
            process.terminate()
            process.wait()
            print(f"✅ تم إيقاف {service_name}")
        
        if frontend_process:
            frontend_process.terminate()
            frontend_process.wait()
            print("✅ تم إيقاف الواجهة الأمامية")
        
        print("🛑 تم إيقاف النظام بالكامل")
        return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف النظام بواسطة المستخدم")
        sys.exit(0)
    except Exception as e:
        print(f"❌ خطأ غير متوقع: {e}")
        sys.exit(1) 