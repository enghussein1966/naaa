#!/usr/bin/env python3
"""
ملف تشغيل سريع باستخدام Docker
"""
import subprocess
import sys
import time
from pathlib import Path

def check_docker():
    """التحقق من وجود Docker"""
    try:
        subprocess.run(["docker", "--version"], check=True, capture_output=True)
        print("✅ Docker مثبت")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ خطأ: Docker غير مثبت!")
        print("💡 يرجى تثبيت Docker من https://docker.com/")
        return False

def check_docker_compose():
    """التحقق من وجود Docker Compose"""
    try:
        subprocess.run(["docker-compose", "--version"], check=True, capture_output=True)
        print("✅ Docker Compose مثبت")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ خطأ: Docker Compose غير مثبت!")
        return False

def build_and_run():
    """بناء وتشغيل النظام"""
    print("🔨 بناء وتشغيل النظام باستخدام Docker...")
    
    try:
        # بناء وتشغيل الخدمات
        subprocess.run(["docker-compose", "up", "--build", "-d"], check=True)
        print("✅ تم بناء وتشغيل النظام بنجاح!")
        
        print("\n🌐 الوصول إلى التطبيق:")
        print("   - الواجهة الأمامية: http://localhost:3000")
        print("   - الخادم الخلفي: http://localhost:8000")
        print("   - وثائق API: http://localhost:8000/docs")
        
        print("\n📊 مراقبة السجلات:")
        print("   docker-compose logs -f")
        
        print("\n⏹️  إيقاف النظام:")
        print("   docker-compose down")
        
        # عرض السجلات
        print("\n📋 عرض السجلات (اضغط Ctrl+C للخروج):")
        subprocess.run(["docker-compose", "logs", "-f"])
        
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في بناء/تشغيل النظام: {e}")
    except KeyboardInterrupt:
        print("\n👋 تم إيقاف النظام.")
        stop_services()

def stop_services():
    """إيقاف الخدمات"""
    print("🛑 إيقاف الخدمات...")
    try:
        subprocess.run(["docker-compose", "down"], check=True)
        print("✅ تم إيقاف الخدمات بنجاح!")
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في إيقاف الخدمات: {e}")

def show_status():
    """عرض حالة الخدمات"""
    print("📊 حالة الخدمات:")
    try:
        subprocess.run(["docker-compose", "ps"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في عرض الحالة: {e}")

def main():
    """الدالة الرئيسية"""
    print("🐳 نظام تحليل القلب الشامل - Docker")
    print("=" * 50)
    
    # التحقق من Docker
    if not check_docker():
        return
    
    # التحقق من Docker Compose
    if not check_docker_compose():
        return
    
    # التحقق من وجود docker-compose.yml
    compose_file = Path("docker-compose.yml")
    if not compose_file.exists():
        print("❌ خطأ: ملف docker-compose.yml غير موجود!")
        return
    
    # عرض الخيارات
    print("\nاختر الإجراء المطلوب:")
    print("1. تشغيل النظام")
    print("2. إيقاف النظام")
    print("3. عرض الحالة")
    print("4. إعادة بناء وتشغيل")
    print("5. عرض السجلات")
    print("0. خروج")
    
    while True:
        try:
            choice = input("\nأدخل رقم الإجراء (0-5): ").strip()
            
            if choice == "1":
                build_and_run()
                break
            elif choice == "2":
                stop_services()
                break
            elif choice == "3":
                show_status()
                break
            elif choice == "4":
                print("🔄 إعادة بناء وتشغيل النظام...")
                subprocess.run(["docker-compose", "down"], check=True)
                build_and_run()
                break
            elif choice == "5":
                print("📋 عرض السجلات (اضغط Ctrl+C للخروج):")
                subprocess.run(["docker-compose", "logs", "-f"])
                break
            elif choice == "0":
                print("👋 شكراً لاستخدام النظام!")
                break
            else:
                print("❌ خيار غير صحيح! يرجى إدخال رقم من 0 إلى 5.")
                
        except KeyboardInterrupt:
            print("\n👋 تم إيقاف النظام.")
            break
        except Exception as e:
            print(f"❌ خطأ غير متوقع: {e}")
            break

if __name__ == "__main__":
    main() 