# دليل التثبيت والتشغيل الكامل

## مقدمة

هذا الدليل يوفر تعليمات تفصيلية خطوة بخطوة لتثبيت وتشغيل نظام التحليل الطبي بالذكاء الاصطناعي الكامل.

---

## المتطلبات الأساسية

قبل البدء، تأكد من توفر ما يلي على نظامك:

1.  **Python 3.10 أو أحدث**
2.  **قاعدة بيانات PostgreSQL** (أو SQLite للاختبار)
3.  **Node.js وnpm** (للواجهة الأمامية)
4.  **Git** (اختياري)

---

## الخطوة 1: فك ضغط المشروع

قم بفك ضغط الملف `mano-complete-final.zip` في المجلد الذي تريد العمل فيه:

```bash
unzip mano-complete-final.zip
cd mano-final
```

---

## الخطوة 2: إعداد البيئة الافتراضية (Virtual Environment)

يُنصح بإنشاء بيئة افتراضية لعزل تبعيات المشروع:

```bash
python3 -m venv venv
source venv/bin/activate  # على Linux/Mac
# أو
venv\Scripts\activate  # على Windows
```

---

## الخطوة 3: تثبيت التبعيات

### أ. تبعيات الواجهة الخلفية (Backend)

```bash
pip install -r requirements.txt
```

إذا واجهت أي مشاكل، يمكنك تثبيت المكتبات الأساسية يدوياً:

```bash
pip install fastapi uvicorn pydantic sqlalchemy python-multipart
pip install opencv-python pillow scikit-learn pandas numpy scipy
```

### ب. تبعيات الواجهة الأمامية (Frontend)

انتقل إلى مجلد الواجهة الأمامية وقم بتثبيت التبعيات:

```bash
cd src  # أو المجلد الذي يحتوي على package.json
npm install
cd ..
```

---

## الخطوة 4: إعداد قاعدة البيانات

### أ. إنشاء قاعدة البيانات

إذا كنت تستخدم PostgreSQL:

```bash
createdb medical_ai_db
```

أو يمكنك استخدام SQLite للاختبار (لا يتطلب إعداد):

```bash
# سيتم إنشاء الملف تلقائياً
```

### ب. تكوين سلسلة الاتصال

قم بإنشاء ملف `.env` في المجلد الرئيسي للمشروع:

```bash
touch .env
```

افتح الملف وأضف سلسلة الاتصال:

**لـ PostgreSQL:**
```env
DATABASE_URL=postgresql://username:password@localhost:5432/medical_ai_db
```

**لـ SQLite:**
```env
DATABASE_URL=sqlite:///./medical_ai.db
```

### ج. إنشاء الجداول

قم بتشغيل السكريبت التالي لإنشاء جميع الجداول:

```bash
python -c "from backend.database import Base, engine; from backend import models; Base.metadata.create_all(bind=engine)"
```

أو يمكنك إنشاء ملف `create_tables.py`:

```python
# create_tables.py
from backend.database import Base, engine
from backend import models

print("Creating all tables...")
Base.metadata.create_all(bind=engine)
print("✅ Tables created successfully!")
```

ثم قم بتشغيله:

```bash
python create_tables.py
```

---

## الخطوة 5: تشغيل الواجهة الخلفية (Backend)

### الطريقة 1: استخدام uvicorn مباشرة

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

### الطريقة 2: استخدام السكريبت المرفق

قم بتعديل ملف `run_project.sh` أولاً لتحديث سلسلة اتصال قاعدة البيانات، ثم:

```bash
chmod +x run_project.sh
./run_project.sh
```

بعد التشغيل الناجح، يجب أن ترى رسالة:

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

---

## الخطوة 6: تشغيل الواجهة الأمامية (Frontend)

في نافذة طرفية جديدة:

```bash
cd src  # أو المجلد الذي يحتوي على package.json
npm run dev
```

الواجهة الأمامية ستكون متاحة على `http://localhost:5173` (أو المنفذ المحدد).

---

## الخطوة 7: اختبار النظام

### أ. الوصول إلى التوثيق التفاعلي

افتح المتصفح وانتقل إلى:

[http://localhost:8000/docs](http://localhost:8000/docs)

ستجد واجهة Swagger UI التفاعلية حيث يمكنك اختبار جميع الواجهات البرمجية.

### ب. اختبار endpoint بسيط

جرب فحص الصحة:

[http://localhost:8000/health](http://localhost:8000/health)

يجب أن تحصل على استجابة JSON:

```json
{
  "status": "ok",
  "message": "🚀 Server healthy"
}
```

### ج. اختبار تحليل CBC

استخدم Swagger UI أو أداة مثل Postman لإرسال طلب POST إلى:

```
POST http://localhost:8000/api/lab-analysis/cbc/analyze
```

مع بيانات JSON:

```json
{
  "wbc": 7.5,
  "rbc": 4.8,
  "hemoglobin": 14.5,
  "hematocrit": 42.0,
  "mcv": 88.0,
  "mch": 30.0,
  "mchc": 34.0,
  "platelets": 250.0,
  "neutrophils": 60.0,
  "lymphocytes": 30.0,
  "monocytes": 6.0,
  "eosinophils": 3.0,
  "basophils": 1.0,
  "rdw": 13.5
}
```

---

## الخطوة 8: استكشاف الأخطاء

### مشكلة: خطأ في الاستيراد (Import Error)

**الحل:** تأكد من أنك في المجلد الصحيح وأن البيئة الافتراضية مفعلة.

### مشكلة: خطأ في الاتصال بقاعدة البيانات

**الحل:** تحقق من سلسلة الاتصال في ملف `.env` وتأكد من أن قاعدة البيانات قيد التشغيل.

### مشكلة: المنفذ 8000 مستخدم بالفعل

**الحل:** غيّر المنفذ في أمر التشغيل:

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8001
```

---

## الخطوة 9: الخطوات التالية

بعد التشغيل الناجح:

1.  **استكشف التوثيق**: راجع جميع التقارير المرفقة في المجلد الرئيسي.
2.  **اختبر الواجهات**: جرب جميع endpoints المتاحة في Swagger UI.
3.  **طور الواجهة الأمامية**: ابدأ في بناء واجهات المستخدم للميزات الجديدة.
4.  **دمج النماذج الحقيقية**: استبدل النماذج التجريبية بنماذج ذكاء اصطناعي مدربة.

---

## الدعم

إذا واجهت أي مشاكل، يرجى مراجعة:

- `full_project_integration_report.md`
- `final_api_report.md`
- `comprehensive_analysis_report.md`

أو الاتصال بفريق التطوير.

---

**بالتوفيق في مشروعك!** 🚀
