#!/usr/bin/env python3
"""
ملف تشغيل سريع للخادم الخلفي
"""
import os
import sys
import uvicorn
from pathlib import Path

# إضافة مجلد backend إلى مسار Python
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

def main():
    """تشغيل الخادم الخلفي"""
    print("🚀 بدء تشغيل نظام تحليل القلب الشامل...")
    
    # التحقق من وجود ملف .env
    env_file = backend_path / ".env"
    if not env_file.exists():
        print("⚠️  تحذير: ملف .env غير موجود. سيتم استخدام الإعدادات الافتراضية.")
        print("💡 يمكنك نسخ env.example إلى .env وتعديل الإعدادات.")
    
    # تشغيل الخادم
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main() 