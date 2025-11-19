# 🔧 حل المشاكل - Medical AI System
# Troubleshooting Guide

## 🚨 المشاكل الشائعة | Common Issues

### 1. مشكلة npm غير مثبت | npm Not Installed

**المشكلة**: `❌ خطأ: npm غير مثبت!`

**الحلول**:

#### الحل الأول: تشغيل النظام بدون frontend
```bash
# تشغيل النظام بدون الواجهة الأمامية
python run_backend_only.py

# أو استخدام ملف Windows
run_backend_only.bat
```

#### الحل الثاني: تثبيت Node.js و npm
1. اذهب إلى: https://nodejs.org/
2. حمل وثبت Node.js (يتضمن npm)
3. أعد تشغيل النظام

#### الحل الثالث: تشغيل النظام المحدث
```bash
# النظام المحدث يتعامل مع مشكلة npm تلقائياً
python run_all.py
```

### 2. مشكلة الاستيراد | Import Error

**المشكلة**: `ImportError: cannot import name 'init_security_system'`

**الحل**:
```bash
# اختبار الاستيرادات
python test_imports.py

# أو اختبار بسيط
python run_simple_test.py
```

### 3. مشكلة المتطلبات | Requirements Error

**المشكلة**: `ERROR: No matching distribution found for sqlite3`

**الحل**:
```bash
# sqlite3 مدمج في Python، لا يحتاج تثبيت
pip install -r requirements_complete.txt

# أو تثبيت يدوي للمكتبات الأساسية
pip install flask fastapi sqlalchemy pandas numpy scikit-learn
```

### 4. مشكلة قاعدة البيانات | Database Error

**المشكلة**: `Database connection failed`

**الحل**:
```bash
# إنشاء قاعدة البيانات
python -c "from database_integration import init_database; init_database()"

# أو استخدام SQLite (افتراضي)
# لا يحتاج إعداد إضافي
```

## 🛠️ أوامر التشخيص | Diagnostic Commands

### اختبار النظام الأساسي
```bash
python run_simple.py
```

### اختبار الاستيرادات
```bash
python test_imports.py
```

### اختبار الخادم الخلفي فقط
```bash
python run_backend_only.py
```

### اختبار النظام الكامل
```bash
python complete_system_integration_final.py
```

## 📋 قائمة التحقق | Checklist

### ✅ قبل التشغيل
- [ ] Python 3.8+ مثبت
- [ ] المتطلبات مثبتة: `pip install -r requirements_complete.txt`
- [ ] الملفات موجودة في المجلد الصحيح

### ✅ أثناء التشغيل
- [ ] لا توجد أخطاء استيراد
- [ ] قاعدة البيانات تعمل
- [ ] الخدمات تبدأ بنجاح

### ✅ بعد التشغيل
- [ ] النظام يستجيب على المنفذ المحدد
- [ ] لا توجد أخطاء في السجلات
- [ ] جميع المكونات تعمل

## 🔍 تشخيص المشاكل | Problem Diagnosis

### 1. فحص المتطلبات
```bash
python -c "import flask, fastapi, sqlalchemy, pandas, numpy"
```

### 2. فحص الاستيرادات
```bash
python -c "from utils.auth import get_security_manager; print('Auth OK')"
```

### 3. فحص قاعدة البيانات
```bash
python -c "import sqlite3; print('SQLite OK')"
```

### 4. فحص النظام
```bash
python run_simple_test.py
```

## 🚀 خيارات التشغيل | Run Options

### 1. تشغيل بسيط (موصى به للمبتدئين)
```bash
python run_simple.py
```

### 2. تشغيل الخادم الخلفي فقط
```bash
python run_backend_only.py
```

### 3. تشغيل النظام الكامل
```bash
python complete_system_integration_final.py
```

### 4. تشغيل مع الوضع التفاعلي
```bash
python run_complete_system.py --mode interactive
```

### 5. تشغيل Windows
```bash
run_backend_only.bat
# أو
run_system.bat
```

## 📞 الدعم | Support

إذا استمرت المشاكل:

1. **تحقق من Python**: `python --version`
2. **تحقق من المتطلبات**: `pip list`
3. **تشغيل الاختبار**: `python run_simple.py`
4. **مراجعة السجلات**: فحص ملفات السجل للأخطاء

---

**النظام مصمم للعمل حتى بدون npm!** 🏥✨
