#!/usr/bin/env python3
"""
ملف تشغيل سريع للواجهة الأمامية
"""
import os
import subprocess
import sys
import shutil
from pathlib import Path

def check_env_file():
    """التحقق من وجود ملف البيئة وإنشاؤه إذا لزم الأمر"""
    frontend_path = Path(__file__).parent / "frontend"
    env_file = frontend_path / ".env.local"
    env_example = frontend_path / "env.example"
    
    if not env_file.exists() and env_example.exists():
        print("📝 إنشاء ملف .env.local من env.example...")
        shutil.copy(env_example, env_file)
        print("✅ تم إنشاء .env.local بنجاح!")

def main():
    """تشغيل الواجهة الأمامية"""
    print("🚀 بدء تشغيل واجهة المستخدم...")
    
    frontend_path = Path(__file__).parent / "frontend"
    
    # التحقق من وجود مجلد frontend
    if not frontend_path.exists():
        print("❌ خطأ: مجلد frontend غير موجود!")
        print("💡 تأكد من وجود مجلد frontend في نفس مستوى هذا الملف.")
        return
    
    # التحقق من وجود package.json
    package_json = frontend_path / "package.json"
    if not package_json.exists():
        print("❌ خطأ: ملف package.json غير موجود في مجلد frontend!")
        return
    
    # التحقق من وجود ملف البيئة وإنشاؤه إذا لزم الأمر
    check_env_file()
    
    # التحقق من وجود node_modules
    node_modules = frontend_path / "node_modules"
    if not node_modules.exists():
        print("📦 تثبيت التبعيات...")
        try:
            subprocess.run(["npm", "install"], cwd=frontend_path, check=True)
            print("✅ تم تثبيت التبعيات بنجاح!")
        except subprocess.CalledProcessError:
            print("❌ خطأ في تثبيت التبعيات!")
            return
        except FileNotFoundError:
            print("❌ خطأ: Node.js غير مثبت!")
            print("💡 يرجى تثبيت Node.js من https://nodejs.org/")
            return
    
    # تشغيل التطبيق
    print("🌐 تشغيل خادم التطوير...")
    print("📍 ستكون الواجهة متاحة على: http://localhost:3000")
    print("🔗 يجب أن يكون الخادم الخلفي يعمل على: http://localhost:8000")
    print("=" * 50)
    try:
        subprocess.run(["npm", "run", "dev"], cwd=frontend_path)
    except KeyboardInterrupt:
        print("\n👋 تم إيقاف الخادم.")
    except Exception as e:
        print(f"❌ خطأ في تشغيل الخادم: {e}")

if __name__ == "__main__":
    main() 