# دليل الربط والتكامل بين المشاريع

## نظرة عامة

هذا المشروع المتكامل يجمع بين نظامين قويين:

1. **نظام التحليل الطبي بالذكاء الاصطناعي** (Medical AI Analysis System)
2. **نظام مقارنة المحتوى متعدد الوسائط** (Multimodal Content Comparison System)

---

## البنية المتكاملة

```
mano-final/
├── backend/                          # النظام الطبي الرئيسي
│   ├── ai_models/                    # نماذج التحليل الطبي
│   ├── routes/                       # واجهات برمجية طبية
│   └── app.py                        # التطبيق الرئيسي
├── multimodal_comparator/            # نظام مقارنة المحتوى
│   ├── backend/                      # واجهة خلفية للمقارنة
│   ├── frontend/                     # واجهة أمامية React
│   ├── processors/                   # معالجات الوسائط المتعددة
│   └── api/                          # واجهات برمجية للمقارنة
└── src/                              # الواجهة الأمامية الطبية
```

---

## سيناريوهات الاستخدام المتكاملة

### 1. تحليل ومقارنة الصور الطبية

يمكن استخدام النظامين معًا لتحليل ومقارنة الصور الطبية:

**الخطوة 1**: استخدم نظام التحليل الطبي لتحليل صورة أشعة سينية:
```bash
POST /api/medical-imaging/xray/chest/analyze
```

**الخطوة 2**: استخدم نظام المقارنة لمقارنة صورتين طبيتين:
```bash
POST /api/compare/images
```

### 2. معالجة التقارير الطبية النصية

**السيناريو**: تحليل ومقارنة تقارير طبية متعددة

**الخطوة 1**: استخدم NLP الطبي لتحليل التقرير:
```bash
POST /api/nlp/analyze-report
```

**الخطوة 2**: استخدم نظام المقارنة النصية لمقارنة التقارير:
```bash
POST /api/compare/text
```

### 3. تحليل الإشارات الحيوية الصوتية

**السيناريو**: تحليل أصوات القلب أو الرئة

**الخطوة 1**: استخدم معالج الصوت في multimodal_comparator لاستخراج الميزات
**الخطوة 2**: استخدم نماذج التحليل الطبي للتشخيص

---

## طرق الربط والتكامل

### الطريقة 1: تشغيل منفصل مع تكامل API

قم بتشغيل كل نظام على منفذ مختلف:

```bash
# النظام الطبي على المنفذ 8000
uvicorn backend.app:app --port 8000

# نظام المقارنة على المنفذ 8001
cd multimodal_comparator
uvicorn backend.api.main:app --port 8001
```

ثم استخدم API Gateway أو Nginx لتوجيه الطلبات.

### الطريقة 2: دمج مباشر في تطبيق واحد

قم بإنشاء ملف `integrated_app.py`:

```python
from fastapi import FastAPI
from backend.app import app as medical_app
from multimodal_comparator.backend.api.main import app as comparator_app

app = FastAPI(title="Integrated Medical AI System")

# Mount medical system
app.mount("/medical", medical_app)

# Mount comparator system
app.mount("/comparator", comparator_app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### الطريقة 3: استخدام Docker Compose

قم بإنشاء ملف `docker-compose.yml`:

```yaml
version: '3.8'

services:
  medical-backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/medical_db
    depends_on:
      - db

  comparator-backend:
    build: ./multimodal_comparator/backend
    ports:
      - "8001:8001"
    depends_on:
      - db

  frontend:
    build: ./src
    ports:
      - "3000:3000"
    depends_on:
      - medical-backend
      - comparator-backend

  db:
    image: postgres:14
    environment:
      - POSTGRES_PASSWORD=yourpassword
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## حالات الاستخدام العملية

### حالة 1: مقارنة صور الأشعة السينية قبل وبعد العلاج

```python
import requests

# 1. تحليل الصورة الأولى (قبل العلاج)
response1 = requests.post(
    "http://localhost:8000/api/medical-imaging/xray/chest/analyze",
    files={"file": open("xray_before.jpg", "rb")}
)
diagnosis_before = response1.json()

# 2. تحليل الصورة الثانية (بعد العلاج)
response2 = requests.post(
    "http://localhost:8000/api/medical-imaging/xray/chest/analyze",
    files={"file": open("xray_after.jpg", "rb")}
)
diagnosis_after = response2.json()

# 3. مقارنة الصورتين باستخدام نظام المقارنة
response3 = requests.post(
    "http://localhost:8001/api/compare/images",
    files={
        "image1": open("xray_before.jpg", "rb"),
        "image2": open("xray_after.jpg", "rb")
    }
)
similarity = response3.json()

print(f"التشخيص قبل العلاج: {diagnosis_before['primary_diagnosis']}")
print(f"التشخيص بعد العلاج: {diagnosis_after['primary_diagnosis']}")
print(f"نسبة التشابه: {similarity['similarity_score']}")
```

### حالة 2: تحليل ومقارنة تقارير طبية متعددة

```python
# 1. تحليل التقارير الطبية
reports = ["report1.txt", "report2.txt", "report3.txt"]
analyses = []

for report_file in reports:
    with open(report_file, 'r') as f:
        text = f.read()
    
    response = requests.post(
        "http://localhost:8000/api/nlp/analyze-report",
        json={"text": text}
    )
    analyses.append(response.json())

# 2. مقارنة التقارير
for i in range(len(reports) - 1):
    response = requests.post(
        "http://localhost:8001/api/compare/text",
        json={
            "text1": open(reports[i]).read(),
            "text2": open(reports[i+1]).read()
        }
    )
    print(f"التشابه بين {reports[i]} و {reports[i+1]}: {response.json()['similarity']}")
```

---

## الميزات المتكاملة

### 1. لوحة تحكم موحدة

يمكن إنشاء لوحة تحكم موحدة تجمع بين:
- تحليلات النظام الطبي
- نتائج المقارنة من multimodal_comparator
- إحصائيات شاملة

### 2. قاعدة بيانات مشتركة

يمكن مشاركة قاعدة بيانات واحدة بين النظامين لتخزين:
- نتائج التحليلات الطبية
- نتائج المقارنات
- بيانات المرضى

### 3. نظام مصادقة موحد

استخدم نظام JWT موحد للمصادقة عبر كلا النظامين.

---

## التبعيات المطلوبة

### للنظام الطبي:
```bash
pip install fastapi uvicorn pydantic sqlalchemy
pip install opencv-python pillow scikit-learn pandas numpy
```

### لنظام المقارنة:
```bash
pip install fastapi uvicorn
pip install opencv-python librosa soundfile
pip install torch torchvision transformers
```

---

## الخطوات التالية

1. **اختبار التكامل**: جرب السيناريوهات المذكورة أعلاه
2. **تطوير الواجهة**: أنشئ واجهة موحدة تجمع بين النظامين
3. **تحسين الأداء**: استخدم Redis للتخزين المؤقت
4. **النشر**: استخدم Docker Compose أو Kubernetes للنشر

---

## الدعم والمساعدة

للحصول على المساعدة:
- راجع `README.md` في كل مجلد
- راجع التوثيق في `/docs`
- راجع أمثلة الاستخدام في `/examples`

---

**ملاحظة**: هذا الدليل يوفر إطار عمل للتكامل. يمكنك تخصيصه حسب احتياجاتك الخاصة.
