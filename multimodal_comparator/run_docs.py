#!/usr/bin/env python3
"""
ملف تشغيل سريع للتوثيق
"""
import subprocess
import sys
import os
from pathlib import Path
import webbrowser
import time

def generate_backend_docs():
    """توليد توثيق الخادم الخلفي"""
    print("📚 توليد توثيق الخادم الخلفي...")
    
    backend_path = Path(__file__).parent / "backend"
    docs_path = backend_path / "docs"
    
    # إنشاء مجلد التوثيق
    docs_path.mkdir(exist_ok=True)
    
    try:
        # توليد توثيق API باستخدام FastAPI
        subprocess.run([
            sys.executable, "-m", "uvicorn", "app.main:app", 
            "--host", "0.0.0.0", "--port", "8000"
        ], cwd=backend_path, check=True)
        
        print("✅ تم توليد توثيق API!")
        print("🌐 يمكنك الوصول إلى التوثيق على: http://localhost:8000/docs")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في توليد توثيق API: {e}")
    except FileNotFoundError:
        print("❌ خطأ: uvicorn غير مثبت!")

def generate_code_docs():
    """توليد توثيق الكود"""
    print("📚 توليد توثيق الكود...")
    
    backend_path = Path(__file__).parent / "backend"
    
    try:
        # توليد توثيق Python باستخدام pdoc
        subprocess.run([
            sys.executable, "-m", "pdoc", "--html", "--output-dir", "docs", "app"
        ], cwd=backend_path, check=True)
        print("✅ تم توليد توثيق الكود!")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في توليد توثيق الكود: {e}")
    except FileNotFoundError:
        print("💡 يمكنك تثبيت pdoc: pip install pdoc")

def open_docs():
    """فتح التوثيق في المتصفح"""
    print("🌐 فتح التوثيق في المتصفح...")
    
    try:
        # فتح توثيق API
        webbrowser.open("http://localhost:8000/docs")
        time.sleep(1)
        
        # فتح توثيق الكود
        backend_path = Path(__file__).parent / "backend"
        docs_path = backend_path / "docs" / "app" / "index.html"
        if docs_path.exists():
            webbrowser.open(f"file://{docs_path.absolute()}")
        
        print("✅ تم فتح التوثيق في المتصفح!")
        
    except Exception as e:
        print(f"❌ خطأ في فتح التوثيق: {e}")

def create_readme():
    """إنشاء ملف README شامل"""
    print("📝 إنشاء ملف README شامل...")
    
    readme_content = """# نظام تحليل القلب الشامل - التوثيق

## نظرة عامة
هذا المجلد يحتوي على التوثيق الشامل لنظام تحليل القلب.

## الملفات المتاحة

### 1. توثيق API
- **الموقع**: http://localhost:8000/docs
- **الوصف**: توثيق تفاعلي لجميع نقاط النهاية في API
- **الميزات**: 
  - اختبار API مباشرة
  - أمثلة للطلبات والاستجابات
  - مخططات البيانات

### 2. توثيق الكود
- **الموقع**: `docs/app/index.html`
- **الوصف**: توثيق مفصل لجميع الدوال والكلاسات
- **الميزات**:
  - شرح مفصل لكل دالة
  - أمثلة للاستخدام
  - مخططات للكلاسات

### 3. دليل المستخدم
- **الملف**: `user_guide.md`
- **الوصف**: دليل شامل لاستخدام النظام
- **المحتوى**:
  - خطوات التثبيت
  - دليل الاستخدام
  - حل المشاكل الشائعة

### 4. دليل المطور
- **الملف**: `developer_guide.md`
- **الوصف**: دليل للمطورين
- **المحتوى**:
  - هيكل المشروع
  - إرشادات التطوير
  - معايير الكود

## كيفية الاستخدام

### 1. تشغيل الخادم
```bash
cd backend
python -m uvicorn app.main:app --reload
```

### 2. الوصول إلى التوثيق
- توثيق API: http://localhost:8000/docs
- توثيق الكود: افتح `docs/app/index.html` في المتصفح

### 3. توليد التوثيق من جديد
```bash
python run_docs.py
```

## المساهمة في التوثيق

### إضافة تعليقات للكود
```python
def analyze_ecg(ecg_data: np.ndarray) -> Dict:
    """
    تحليل بيانات ECG
    
    Args:
        ecg_data: مصفوفة تحتوي على بيانات ECG
        
    Returns:
        Dict: نتائج التحليل
        
    Example:
        >>> data = np.random.rand(1000)
        >>> result = analyze_ecg(data)
        >>> print(result['heart_rate'])
        72.5
    """
    # الكود هنا
    pass
```

### تحديث README
- تحديث الميزات الجديدة
- إضافة أمثلة للاستخدام
- تحديث روابط التوثيق

## المشاكل الشائعة

### 1. الخادم لا يعمل
- تأكد من تثبيت جميع التبعيات
- تحقق من إعدادات البيئة
- راجع سجلات الخطأ

### 2. التوثيق لا يظهر
- تأكد من تشغيل الخادم
- تحقق من المنفذ 8000
- امسح ذاكرة التخزين المؤقت للمتصفح

### 3. أخطاء في توليد التوثيق
- تأكد من تثبيت pdoc
- تحقق من صحة الكود
- راجع رسائل الخطأ

## الدعم
إذا واجهت مشاكل في التوثيق، يرجى:
1. مراجعة هذا الدليل
2. فتح issue في GitHub
3. التواصل مع فريق التطوير
"""
    
    docs_path = Path(__file__).parent / "docs"
    docs_path.mkdir(exist_ok=True)
    
    readme_file = docs_path / "README.md"
    with open(readme_file, "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print("✅ تم إنشاء ملف README للتوثيق!")

def main():
    """الدالة الرئيسية"""
    print("📚 نظام تحليل القلب الشامل - التوثيق")
    print("=" * 50)
    
    print("\nاختر الإجراء المطلوب:")
    print("1. توليد جميع التوثيق")
    print("2. توليد توثيق API فقط")
    print("3. توليد توثيق الكود فقط")
    print("4. فتح التوثيق في المتصفح")
    print("5. إنشاء ملف README للتوثيق")
    print("0. خروج")
    
    while True:
        try:
            choice = input("\nأدخل رقم الإجراء (0-5): ").strip()
            
            if choice == "1":
                print("\n🚀 توليد جميع التوثيق...")
                generate_backend_docs()
                generate_code_docs()
                create_readme()
                print("\n✅ تم إكمال جميع التوثيق!")
                break
            elif choice == "2":
                generate_backend_docs()
                break
            elif choice == "3":
                generate_code_docs()
                break
            elif choice == "4":
                open_docs()
                break
            elif choice == "5":
                create_readme()
                break
            elif choice == "0":
                print("👋 شكراً لاستخدام نظام التوثيق!")
                break
            else:
                print("❌ خيار غير صحيح! يرجى إدخال رقم من 0 إلى 5.")
                
        except KeyboardInterrupt:
            print("\n👋 تم إيقاف نظام التوثيق.")
            break
        except Exception as e:
            print(f"❌ خطأ غير متوقع: {e}")
            break

if __name__ == "__main__":
    main() 