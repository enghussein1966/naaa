# 📘 دليل الاستخدام الشامل - Medical AI Ultimate

## المحتويات

1. [نظرة عامة](#نظرة-عامة)
2. [التثبيت والإعداد](#التثبيت-والإعداد)
3. [استخدام النماذج المتقدمة](#استخدام-النماذج-المتقدمة)
4. [التدريب](#التدريب)
5. [الواجهات البرمجية](#الواجهات-البرمجية)
6. [أمثلة عملية](#أمثلة-عملية)

---

## نظرة عامة

**Medical AI Ultimate** هو نظام طبي متكامل يجمع بين أحدث تقنيات الذكاء الاصطناعي في المجال الطبي. يتضمن النظام أربع مكتبات متقدمة:

### 1. MONAI - تحليل الصور الطبية

**الاستخدامات:**
- تجزئة أورام الدماغ في صور MRI
- تجزئة الأعضاء في صور CT
- كشف الآفات في الصور الطبية
- تحليل الصور ثلاثية الأبعاد

**المزايا:**
- دقة عالية في التجزئة
- دعم كامل للصور ثلاثية الأبعاد
- تقنيات تعزيز بيانات متقدمة
- سهولة التدريب والتخصيص

### 2. nnU-Net - التجزئة الذاتية التكوين

**الاستخدامات:**
- تجزئة الأعضاء المتعددة
- كشف وتحديد الأورام
- تحليل الأنسجة
- قياس حجم الهياكل التشريحية

**المزايا:**
- تكوين تلقائي للمعلمات
- أداء متفوق على معظم المهام
- لا يحتاج إلى ضبط يدوي
- نتائج قابلة للتكرار

### 3. BioBERT - فهم النصوص الطبية

**الاستخدامات:**
- استخلاص الكيانات الطبية من التقارير
- الإجابة على الأسئلة الطبية
- تصنيف التقارير السريرية
- تلخيص الملاحظات الطبية

**المزايا:**
- مدرب على نصوص طبية ضخمة
- فهم عميق للمصطلحات الطبية
- دقة عالية في الاستخلاص
- دعم متعدد اللغات

### 4. DeepVariant - تحليل الجينوم

**الاستخدامات:**
- كشف الطفرات الجينية
- تحليل التسلسل الجيني
- تحديد المخاطر الوراثية
- الطب الشخصي

**المزايا:**
- دقة تفوق الطرق التقليدية
- سرعة معالجة عالية
- دعم أنواع متعددة من التسلسل
- تكامل مع قواعد البيانات السريرية

---

## التثبيت والإعداد

### الطريقة 1: باستخدام Docker (موصى بها)

```bash
# 1. بناء الصورة
docker-compose build

# 2. تشغيل الخدمات
docker-compose up -d

# 3. التحقق من التشغيل
curl http://localhost:8000/docs
```

### الطريقة 2: التثبيت اليدوي

```bash
# 1. إنشاء بيئة افتراضية
python -m venv venv
source venv/bin/activate  # Linux/Mac
# أو
venv\Scripts\activate  # Windows

# 2. تثبيت المتطلبات
pip install -r requirements_ultimate.txt

# 3. تشغيل التطبيق
uvicorn backend.app:app --reload
```

---

## استخدام النماذج المتقدمة

### 1. MONAI - تجزئة الصور الطبية

#### مثال: تجزئة ورم دماغي

```python
from backend.ai_models.advanced import monai_wrapper
import numpy as np

# تحميل صورة MRI (مثال)
mri_volume = np.load('path/to/mri_volume.npy')

# تنفيذ التجزئة
result = monai_wrapper.segment_medical_image(
    image=mri_volume,
    preprocessing=True
)

print(f"تم كشف {result['regions_detected']} منطقة")
print(f"تحليل الحجم: {result['volume_analysis']}")
```

#### مثال: تدريب نموذج MONAI

```python
from training.train_manager import TrainingManager

manager = TrainingManager()

result = manager.train_monai_model(
    train_data_path="./datasets/medical_images/train",
    val_data_path="./datasets/medical_images/val",
    model_type="unet"
)

print(f"أفضل Dice Score: {result['training_log']['best_dice']}")
```

---

### 2. BioBERT - معالجة النصوص الطبية

#### مثال: استخلاص الكيانات الطبية

```python
from backend.ai_models.advanced import biobert_wrapper

text = """
المريض يعاني من ارتفاع ضغط الدم ويتناول دواء Lisinopril.
تم تشخيص مرض السكري من النوع الثاني منذ 5 سنوات.
"""

result = biobert_wrapper.extract_biomedical_entities(text)

for entity in result['entities']:
    print(f"{entity['type']}: {entity['text']} (ثقة: {entity['confidence']})")
```

#### مثال: الإجابة على سؤال طبي

```python
question = "ما هو علاج ارتفاع ضغط الدم؟"
context = """
ارتفاع ضغط الدم يُعالج عادةً بمجموعة من الأدوية مثل مثبطات الإنزيم المحول للأنجيوتنسين،
حاصرات بيتا، ومدرات البول. يُنصح أيضاً بتغيير نمط الحياة.
"""

result = biobert_wrapper.answer_medical_question(question, context)
print(f"الإجابة: {result['answer']}")
print(f"الثقة: {result['confidence']}")
```

---

### 3. DeepVariant - تحليل الجينوم

#### مثال: كشف الطفرات الجينية

```python
from backend.ai_models.advanced import deepvariant_wrapper

result = deepvariant_wrapper.call_variants(
    bam_file="path/to/sample.bam",
    ref_genome="path/to/reference.fasta",
    output_vcf="output/variants.vcf"
)

print(f"تم كشف {result['variants_detected']} طفرة")
print(f"SNPs: {result['quality_metrics']['snps']}")
print(f"Indels: {result['quality_metrics']['indels']}")
```

#### مثال: توليد تقرير جيني

```python
result = deepvariant_wrapper.generate_report(
    vcf_file="output/variants.vcf",
    patient_id="P123456"
)

for finding in result['report']['key_findings']:
    print(f"الجين: {finding['gene']}")
    print(f"الأهمية: {finding['significance']}")
    print(f"التوصية: {finding['recommendation']}")
```

---

### 4. nnU-Net - التجزئة المتقدمة

#### مثال: تحضير البيانات

```python
from backend.ai_models.advanced import nnunet_wrapper

result = nnunet_wrapper.prepare_dataset(
    images=['image1.nii.gz', 'image2.nii.gz'],
    labels=['label1.nii.gz', 'label2.nii.gz'],
    dataset_name="LiverTumor"
)

print(f"تم تحضير {result['num_training_cases']} حالة")
```

#### مثال: التدريب

```python
result = nnunet_wrapper.train(
    configuration="3d_fullres",
    fold=0,
    num_epochs=1000
)

print(f"أفضل Dice: {result['training_log']['best_dice']}")
```

---

## التدريب

### إنشاء عينات تدريبية

```python
from training.sample_manager import SampleManager

manager = SampleManager()

# إنشاء جميع أنواع العينات
result = manager.generate_all_samples()

print(f"تم إنشاء {result['total_samples']} عينة")
```

### تدريب نموذج محدد

```python
from training.train_manager import TrainingManager

manager = TrainingManager()

# تدريب نموذج ECG
result = manager.train_ecg_model(
    train_data_path="./datasets/biosignals/train",
    val_data_path="./datasets/biosignals/val"
)
```

---

## الواجهات البرمجية

### تحليل متعدد الوسائط

```bash
curl -X POST "http://localhost:8000/api/advanced-ai/combined-analysis" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "P123456",
    "clinical_text": "المريض يعاني من ألم في الصدر",
    "genomic_vcf": "path/to/variants.vcf"
  }'
```

### تجزئة صورة طبية

```bash
curl -X POST "http://localhost:8000/api/advanced-ai/monai/segment" \
  -H "Content-Type: application/json" \
  -d '{
    "image_data": [[[...]]],
    "model_type": "unet",
    "preprocessing": true
  }'
```

### استخلاص كيانات طبية

```bash
curl -X POST "http://localhost:8000/api/advanced-ai/biobert/extract-entities" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "المريض يعاني من ارتفاع ضغط الدم"
  }'
```

---

## أمثلة عملية

### سيناريو 1: تحليل شامل لمريض سرطان

```python
# 1. تحليل صورة MRI للدماغ
mri_result = monai_wrapper.segment_medical_image(mri_volume)

# 2. تحليل التقرير السريري
text_result = biobert_wrapper.extract_biomedical_entities(clinical_report)

# 3. تحليل الجينوم
genomic_result = deepvariant_wrapper.generate_report(vcf_file, patient_id)

# 4. دمج النتائج
comprehensive_report = {
    'imaging': mri_result,
    'clinical_text': text_result,
    'genomics': genomic_result
}
```

### سيناريو 2: فحص دوري شامل

```python
# 1. تحليل صورة أشعة سينية للصدر
from backend.ai_models.medical_imaging import xray_analysis

xray_result = xray_analysis.analyze_chest_xray(xray_image)

# 2. تحليل نتائج التحاليل المختبرية
from backend.ai_models.lab_analysis import lab_test_analyzer

lab_result = lab_test_analyzer.analyze_cbc(cbc_values)

# 3. تحليل تخطيط القلب
from backend.ai_models.biosignals import ecg_analyzer

ecg_result = ecg_analyzer.analyze_ecg(ecg_signal)

# 4. إنشاء تقرير شامل
health_report = {
    'chest_xray': xray_result,
    'lab_tests': lab_result,
    'ecg': ecg_result,
    'overall_assessment': 'صحة جيدة'
}
```

---

## الخلاصة

**Medical AI Ultimate** يوفر منصة متكاملة وشاملة لجميع احتياجات التحليل الطبي بالذكاء الاصطناعي. من خلال دمج أحدث المكتبات والتقنيات، يمكن للنظام تقديم تحليلات دقيقة وشاملة تغطي جميع جوانب الرعاية الصحية.

---

**تم التطوير بواسطة: Manus AI**  
**الإصدار: 3.0.0**  
**التاريخ: نوفمبر 2024**
