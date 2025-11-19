#!/usr/bin/env python3
"""
ملف تشغيل شامل لنظام تحليل القلب الشامل
"""
import os
import subprocess
import sys
import time
import threading
from pathlib import Path

def run_backend():
    """تشغيل الخادم الخلفي"""
    print("🔧 بدء تشغيل الخادم الخلفي...")
    backend_path = Path(__file__).parent / "backend"
    
    try:
        subprocess.run([sys.executable, "run_backend.py"], cwd=Path(__file__).parent)
    except KeyboardInterrupt:
        print("👋 تم إيقاف الخادم الخلفي.")
    except Exception as e:
        print(f"❌ خطأ في تشغيل الخادم الخلفي: {e}")

def run_frontend():
    """تشغيل الواجهة الأمامية"""
    print("🌐 بدء تشغيل الواجهة الأمامية...")
    frontend_path = Path(__file__).parent / "frontend"
    
    try:
        subprocess.run([sys.executable, "run_frontend.py"], cwd=Path(__file__).parent)
    except KeyboardInterrupt:
        print("👋 تم إيقاف الواجهة الأمامية.")
    except Exception as e:
        print(f"❌ خطأ في تشغيل الواجهة الأمامية: {e}")

def check_dependencies():
    """التحقق من التبعيات"""
    print("🔍 التحقق من التبعيات...")
    
    # التحقق من Python
    if sys.version_info < (3, 8):
        print("❌ خطأ: Python 3.8 أو أحدث مطلوب!")
        return False
    
    # التحقق من Node.js
    try:
        subprocess.run(["node", "--version"], check=True, capture_output=True)
        print("✅ Node.js مثبت")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ خطأ: Node.js غير مثبت!")
        print("💡 يرجى تثبيت Node.js من https://nodejs.org/")
        return False
    
    # التحقق من npm
    try:
        subprocess.run(["npm", "--version"], check=True, capture_output=True)
        print("✅ npm مثبت")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️ تحذير: npm غير مثبت!")
        print("💡 يمكن تشغيل النظام بدون الواجهة الأمامية")
        print("💡 لتثبيت npm: https://nodejs.org/")
        # لا نعيد False هنا، نسمح بتشغيل النظام بدون frontend
    
    return True

def setup_environment():
    """إعداد البيئة"""
    print("⚙️  إعداد البيئة...")
    
    # نسخ ملف البيئة
    backend_path = Path(__file__).parent / "backend"
    env_example = backend_path / "env.example"
    env_file = backend_path / ".env"
    
    if not env_file.exists() and env_example.exists():
        print("📝 إنشاء ملف .env...")
        import shutil
        shutil.copy(env_example, env_file)
        print("✅ تم إنشاء ملف .env")
    
    # تثبيت تبعيات Python
    requirements_file = backend_path / "requirements.txt"
    if requirements_file.exists():
        print("📦 تثبيت تبعيات Python...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], check=True)
            print("✅ تم تثبيت تبعيات Python")
        except subprocess.CalledProcessError:
            print("❌ خطأ في تثبيت تبعيات Python!")
            return False
    
    # تثبيت تبعيات Node.js
    frontend_path = Path(__file__).parent / "frontend"
    package_json = frontend_path / "package.json"
    if package_json.exists():
        node_modules = frontend_path / "node_modules"
        if not node_modules.exists():
            print("📦 تثبيت تبعيات Node.js...")
            try:
                subprocess.run(["npm", "install"], cwd=frontend_path, check=True)
                print("✅ تم تثبيت تبعيات Node.js")
            except subprocess.CalledProcessError:
                print("❌ خطأ في تثبيت تبعيات Node.js!")
                return False
        
        # إنشاء ملف البيئة للواجهة الأمامية
        env_file = frontend_path / ".env.local"
        env_example = frontend_path / "env.example"
        if not env_file.exists() and env_example.exists():
            print("📝 إنشاء ملف .env.local للواجهة الأمامية...")
            import shutil
            shutil.copy(env_example, env_file)
            print("✅ تم إنشاء ملف .env.local للواجهة الأمامية")
    
    return True

def main():
    """الدالة الرئيسية"""
    print("🏥 نظام تحليل القلب الشامل")
    print("=" * 50)
    
    # التحقق من التبعيات
    if not check_dependencies():
        return
    
    # إعداد البيئة
    if not setup_environment():
        return
    
    print("\n🚀 بدء تشغيل النظام...")
    print("💡 اضغط Ctrl+C لإيقاف النظام")
    print("-" * 50)
    
    # تشغيل الخادم الخلفي في خيط منفصل
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # انتظار قليل لبدء الخادم الخلفي
    time.sleep(3)
    
    # التحقق من وجود npm قبل تشغيل الواجهة الأمامية
    try:
        subprocess.run(["npm", "--version"], check=True, capture_output=True)
        # تشغيل الواجهة الأمامية
        run_frontend()
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️ npm غير متوفر - تشغيل النظام بدون الواجهة الأمامية")
        print("💡 النظام يعمل في الخلفية على المنفذ 8080")
        print("💡 يمكن الوصول للواجهة عبر: http://localhost:8080")
        
        # انتظار حتى يتم إيقاف النظام يدوياً
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 تم إيقاف النظام.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 تم إيقاف النظام.")
    except Exception as e:
        print(f"❌ خطأ غير متوقع: {e}") 