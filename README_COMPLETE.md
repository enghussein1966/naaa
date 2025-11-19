# نظام التحليل الطبي بالذكاء الاصطناعي - النسخة الكاملة

## نظرة عامة

هذا هو **المشروع الكامل** لنظام التحليل الطبي بالذكاء الاصطناعي بعد دمج جميع الإضافات والتحسينات المطلوبة. يتضمن المشروع خوارزميات متقدمة للتحليل الطبي تشمل:

- **تحليل الصور الطبية** (X-ray, MRI, CT, Ultrasound)
- **تحليل التحاليل المختبرية** (CBC, وظائف الكبد والكلى، الدهون، الغدة الدرقية)
- **تحليل الإشارات الحيوية** (ECG, ضغط الدم، معدل ضربات القلب)
- **معالجة النصوص الطبية** (تحليل التقارير، استخلاص الكيانات، التلخيص)

---

## محتويات المشروع

```
mano-final/
├── backend/                          # الواجهة الخلفية (Backend)
│   ├── ai_models/                    # نماذج الذكاء الاصطناعي
│   │   ├── medical_imaging/          # نماذج تحليل الصور الطبية
│   │   ├── lab_analysis/             # نماذج تحليل التحاليل المختبرية
│   │   ├── biosignals/               # نماذج تحليل الإشارات الحيوية
│   │   └── nlp_medical/              # نماذج معالجة النصوص الطبية
│   ├── routes/                       # المسارات (API Endpoints)
│   │   ├── advanced_ai_routes.py     # مسارات الذكاء الاصطناعي المتقدمة
│   │   ├── medical_imaging_apis.py   # واجهات تحليل الصور الطبية
│   │   ├── lab_analysis_apis.py      # واجهات تحليل التحاليل المختبرية
│   │   ├── biosignals_apis.py        # واجهات تحليل الإشارات الحيوية
│   │   └── nlp_medical_apis.py       # واجهات معالجة النصوص الطبية
│   ├── migrations/                   # سكريبتات تهجير قاعدة البيانات
│   ├── models.py                     # نماذج قاعدة البيانات (محدثة)
│   └── app.py                        # الملف الرئيسي للتطبيق (محدث)
├── src/                              # الواجهة الأمامية (Frontend)
├── requirements.txt                  # التبعيات الأساسية
├── run_project.sh                    # سكريبت التشغيل
└── التقارير والتوثيق/
    ├── comprehensive_analysis_report.md
    ├── detailed_ai_medical_analysis_map.md
    ├── suggested_improvements.md
    ├── final_implementation_report.md
    ├── final_api_report.md
    └── full_project_integration_report.md
```

---

## خطوات التشغيل السريع

### 1. تثبيت التبعيات

```bash
pip install -r requirements.txt
```

### 2. إعداد قاعدة البيانات

قم بإنشاء ملف `.env` في المجلد الرئيسي وأضف سلسلة اتصال قاعدة البيانات:

```env
DATABASE_URL="postgresql://user:password@host:port/database_name"
```

### 3. إنشاء الجداول

```bash
python -c "from backend.database import Base, engine; from backend import models; Base.metadata.create_all(bind=engine)"
```

### 4. تشغيل الخادم

```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

أو استخدم السكريبت المرفق (بعد تعديل إعدادات قاعدة البيانات):

```bash
bash run_project.sh
```

---

## الواجهات البرمجية (APIs)

بعد تشغيل الخادم، يمكنك الوصول إلى:

- **التوثيق التفاعلي (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **الصفحة الرئيسية**: [http://localhost:8000](http://localhost:8000)
- **فحص الصحة**: [http://localhost:8000/health](http://localhost:8000/health)

### أمثلة على الواجهات البرمجية الجديدة:

#### تحليل الصور الطبية
- `POST /api/medical-imaging/xray/chest/analyze`
- `POST /api/medical-imaging/mri/brain/tumor-detection`
- `POST /api/medical-imaging/ct/lung-nodule-detection`

#### تحليل التحاليل المختبرية
- `POST /api/lab-analysis/cbc/analyze`
- `POST /api/lab-analysis/liver/analyze`
- `POST /api/lab-analysis/kidney/analyze`
- `POST /api/lab-analysis/lipid/analyze`

#### تحليل الإشارات الحيوية
- `POST /api/biosignals/ecg/analyze`
- `POST /api/biosignals/ecg/hrv-analysis`
- `POST /api/biosignals/blood-pressure/analyze`

#### معالجة النصوص الطبية
- `POST /api/nlp/analyze-report`
- `POST /api/nlp/extract-entities`
- `POST /api/nlp/summarize`

---

## التقارير المرفقة

يحتوي المشروع على مجموعة شاملة من التقارير التوثيقية:

1. **comprehensive_analysis_report.md**: تحليل شامل للمشروع ونقاط القوة والضعف
2. **detailed_ai_medical_analysis_map.md**: خريطة مفصلة لخوارزميات التحليل الطبي
3. **suggested_improvements.md**: قائمة بالإضافات المقترحة مصنفة حسب الأولوية
4. **final_implementation_report.md**: تقرير التنفيذ النهائي للنماذج
5. **final_api_report.md**: تقرير شامل عن جميع الواجهات البرمجية
6. **full_project_integration_report.md**: دليل الدمج والتشغيل الكامل

---

## الميزات الرئيسية

### 1. تحليل الصور الطبية
- كشف الأمراض من صور الأشعة السينية (الالتهاب الرئوي، السل، COVID-19)
- كشف وتجزئة أورام الدماغ من صور الرنين المغناطيسي
- كشف العقيدات الرئوية في الأشعة المقطعية
- تحليل صور الموجات فوق الصوتية للكبد

### 2. تحليل التحاليل المختبرية
- تحليل تعداد الدم الكامل (CBC) مع كشف الأنيميا والعدوى
- تحليل وظائف الكبد والكلى
- تحليل ملف الدهون وتقييم مخاطر القلب والأوعية الدموية
- تحليل وظائف الغدة الدرقية

### 3. تحليل الإشارات الحيوية
- كشف اضطرابات نظم القلب من إشارات ECG
- تحليل تقلب معدل ضربات القلب (HRV)
- تحليل ضغط الدم وتصنيف ارتفاع ضغط الدم
- مراقبة معدل ضربات القلب

### 4. معالجة النصوص الطبية
- تلخيص التقارير الطبية
- استخلاص الكيانات (أمراض، أدوية، أعراض)
- تصنيف التخصص الطبي
- استخراج خطط العلاج

---

## الدعم الفني

للحصول على المساعدة أو الإبلاغ عن المشاكل، يرجى مراجعة التقارير المرفقة أو الاتصال بفريق التطوير.

---

## الترخيص

هذا المشروع مخصص للاستخدام التعليمي والبحثي. يرجى استشارة متخصص طبي مؤهل قبل اتخاذ أي قرارات طبية بناءً على نتائج التحليل.

---

**تم التطوير بواسطة**: Manus AI  
**تاريخ الإصدار**: 2024
