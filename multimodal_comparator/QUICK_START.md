# 🚀 Quick Start Guide - Medical AI System
# دليل البدء السريع - نظام الذكاء الاصطناعي الطبي

## ⚡ البدء السريع | Quick Start

### 1. تثبيت المتطلبات | Install Requirements

```bash
# تثبيت متطلبات Python
pip install -r requirements_complete.txt
```

### 2. اختبار النظام | Test System

```bash
# اختبار بسيط للنظام
python run_simple_test.py

# أو اختبار الاستيرادات
python test_imports.py
```

### 3. تشغيل النظام | Run System

#### Windows:
```bash
# تشغيل النظام (Windows)
run_system.bat
```

#### Linux/Mac:
```bash
# تشغيل النظام الكامل
python complete_system_integration_final.py

# أو الوضع التفاعلي
python run_complete_system.py --mode interactive --start-services
```

## 🔧 حل المشاكل الشائعة | Troubleshooting

### مشكلة الاستيراد | Import Error
```bash
# إذا ظهر خطأ في الاستيراد
python test_imports.py
```

### مشكلة المتطلبات | Requirements Error
```bash
# إعادة تثبيت المتطلبات
pip install -r requirements_complete.txt --force-reinstall
```

### مشكلة قاعدة البيانات | Database Error
```bash
# إنشاء قاعدة البيانات
python -c "from database_integration import init_database; init_database()"
```

## 📊 المكونات المتاحة | Available Components

- ✅ **Config Manager** - إدارة التكوين
- ✅ **Data Manager** - إدارة البيانات  
- ✅ **Model Manager** - إدارة النماذج
- ✅ **Service Manager** - إدارة الخدمات
- ✅ **Security System** - نظام الأمان
- ✅ **Monitoring System** - نظام المراقبة
- ✅ **Backup System** - نظام النسخ الاحتياطي
- ✅ **Error Handling** - معالجة الأخطاء
- ✅ **Authentication** - نظام المصادقة
- ✅ **Database Integration** - تكامل قاعدة البيانات

## 🎯 الأوامر المفيدة | Useful Commands

```bash
# اختبار النظام
python run_simple_test.py

# تشغيل النظام الكامل
python complete_system_integration_final.py

# الوضع التفاعلي
python run_complete_system.py --mode interactive

# الوضع الخدمة
python run_complete_system.py --mode daemon

# مع النسخ الاحتياطي
python run_complete_system.py --backup --start-services
```

## 📞 الدعم | Support

إذا واجهت أي مشاكل:

1. **تحقق من المتطلبات**: `python run_simple_test.py`
2. **تحقق من الاستيرادات**: `python test_imports.py`
3. **راجع التوثيق الكامل**: `FINAL_COMPLETE_SYSTEM_README.md`

---

**النظام جاهز للاستخدام!** 🏥✨