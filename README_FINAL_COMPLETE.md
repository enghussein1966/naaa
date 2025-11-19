# 🏥 Medical AI System - النظام الطبي بالذكاء الاصطناعي

## نظام متكامل 100% - جاهز للإنتاج

---

## 📋 نظرة عامة

نظام طبي شامل يستخدم الذكاء الاصطناعي لتحليل الصور الطبية، الإشارات الحيوية، التحاليل المختبرية، والنصوص الطبية. يتضمن نظام تدريب تلقائي (AutoML) ونظام رسائل متكامل.

### ✨ الميزات الرئيسية

- ✅ **تحليل الصور الطبية**: X-Ray, MRI, CT, Ultrasound
- ✅ **تحليل الإشارات الحيوية**: ECG, EEG, Blood Pressure
- ✅ **تحليل التحاليل المختبرية**: CBC, Liver, Kidney, Lipid Profile
- ✅ **معالجة النصوص الطبية**: BioBERT, NER, Classification
- ✅ **نظام تدريب تلقائي**: AutoML, Model Registry, Deployment
- ✅ **نظام مصادقة متقدم**: Email, Gmail, Yahoo, GitHub, SMS OTP
- ✅ **نظام رسائل شامل**: SMS, Email, In-App Notifications
- ✅ **مكتبات متقدمة**: MONAI, nnU-Net, BioBERT, DeepVariant

---

## 🏗️ البنية المعمارية

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐│
│  │ Dashboard│  │ Analysis │  │ Training │  │Messages ││
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘│
└────────────────────────┬────────────────────────────────┘
                         │ REST API
┌────────────────────────┴────────────────────────────────┐
│                  Backend (FastAPI)                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐│
│  │   Auth   │  │ Analysis │  │ Training │  │Messaging││
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘│
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────┴───────┐  ┌────┴─────┐  ┌──────┴──────┐
│   PostgreSQL  │  │  Redis   │  │   Celery    │
│   (Database)  │  │ (Cache)  │  │  (Tasks)    │
└───────────────┘  └──────────┘  └─────────────┘
```

---

## 🚀 التثبيت والتشغيل

### المتطلبات

- Docker 20.10+
- Docker Compose 2.0+
- 8GB RAM (الحد الأدنى)
- 50GB مساحة تخزين

### خطوات التشغيل

#### 1. استنساخ المشروع

```bash
# فك ضغط الملف
unzip mano-production-complete-final.zip
cd mano-production
```

#### 2. تكوين المتغيرات

```bash
# تحرير ملف .env
nano .env

# أضف مفاتيح API الخاصة بك (اختياري)
OPENAI_API_KEY=your-key
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
```

#### 3. تشغيل النظام

```bash
# تشغيل بأمر واحد
./start_system.sh

# أو يدوياً
docker-compose -f docker-compose.final.yml up -d
```

#### 4. الوصول للنظام

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

---

## 📚 دليل الاستخدام

### 1. إنشاء حساب

```bash
# افتح المتصفح
http://localhost:3000/register

# أو استخدم API مباشرة
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123",
    "name": "اسم المستخدم"
  }'
```

### 2. تسجيل الدخول

```bash
# عبر الواجهة
http://localhost:3000/login

# أو عبر API
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123"
  }'
```

### 3. تحليل صورة طبية

```bash
# رفع صورة أشعة سينية
curl -X POST http://localhost:8000/api/imaging/xray/analyze \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "image=@chest_xray.jpg"
```

### 4. بدء تدريب نموذج

```bash
# إنشاء وظيفة تدريب
curl -X POST http://localhost:8000/api/training/jobs \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Pneumonia Detection Model",
    "model_type": "classification",
    "dataset_id": 1
  }'
```

---

## 🗄️ قاعدة البيانات

### الجداول الرئيسية

| الجدول | الوصف | عدد الأعمدة |
|--------|-------|-------------|
| `users` | بيانات المستخدمين | 15 |
| `oauth_accounts` | حسابات OAuth | 8 |
| `phone_verifications` | التحقق بالهاتف | 10 |
| `xray_analyses` | تحليلات الأشعة | 12 |
| `training_jobs` | وظائف التدريب | 18 |
| `training_models` | النماذج المدربة | 15 |
| `messages` | الرسائل | 12 |

### Migrations

```bash
# تطبيق migrations
docker-compose exec backend alembic upgrade head

# إنشاء migration جديد
docker-compose exec backend alembic revision --autogenerate -m "description"

# التراجع عن migration
docker-compose exec backend alembic downgrade -1
```

---

## 🔌 APIs الرئيسية

### المصادقة

```
POST   /api/auth/register              # تسجيل جديد
POST   /api/auth/login                 # تسجيل دخول
GET    /api/auth/oauth/{provider}      # OAuth (Gmail, Yahoo, GitHub)
POST   /api/auth/phone/send-otp        # إرسال OTP
POST   /api/auth/phone/verify-otp      # التحقق من OTP
```

### التحليل الطبي

```
POST   /api/imaging/xray/analyze       # تحليل X-Ray
POST   /api/imaging/mri/analyze        # تحليل MRI
POST   /api/imaging/ct/analyze         # تحليل CT
POST   /api/biosignals/ecg/analyze     # تحليل ECG
POST   /api/lab/analyze                # تحليل مختبري
```

### التدريب

```
GET    /api/training/jobs              # جميع الوظائف
POST   /api/training/jobs              # إنشاء وظيفة
GET    /api/training/jobs/{id}         # وظيفة محددة
POST   /api/training/jobs/{id}/start   # بدء التدريب
POST   /api/training/jobs/{id}/stop    # إيقاف التدريب
GET    /api/training/models            # جميع النماذج
POST   /api/training/models/{id}/deploy # نشر نموذج
```

### الرسائل

```
GET    /api/messages/inbox             # صندوق الوارد
POST   /api/messages/send              # إرسال رسالة
GET    /api/messages/unread-count      # عدد غير المقروءة
```

---

## 🧪 الاختبارات

### تشغيل الاختبارات

```bash
# جميع الاختبارات
docker-compose exec backend pytest

# مع تقرير التغطية
docker-compose exec backend pytest --cov=. --cov-report=html

# اختبارات محددة
docker-compose exec backend pytest tests/test_auth.py
```

---

## 📊 المراقبة

### Prometheus Metrics

```
http://localhost:9090/metrics
```

### Grafana Dashboards

```
http://localhost:3001
Username: admin
Password: admin
```

### السجلات

```bash
# جميع الخدمات
docker-compose logs -f

# خدمة محددة
docker-compose logs -f backend

# آخر 100 سطر
docker-compose logs --tail=100 backend
```

---

## 🔒 الأمان

### Best Practices المطبقة

- ✅ تشفير كلمات المرور (bcrypt)
- ✅ JWT للمصادقة
- ✅ HTTPS (مع شهادات SSL)
- ✅ Rate Limiting
- ✅ CORS محدد
- ✅ SQL Injection Protection
- ✅ XSS Protection
- ✅ CSRF Protection

### تحديث المفاتيح السرية

```bash
# توليد مفتاح JWT جديد
openssl rand -hex 32

# تحديث في .env
JWT_SECRET=new-generated-key
```

---

## 🛠️ الصيانة

### النسخ الاحتياطي

```bash
# نسخ احتياطي لقاعدة البيانات
docker-compose exec postgres pg_dump -U medical_ai medical_ai_db > backup.sql

# استعادة
docker-compose exec -T postgres psql -U medical_ai medical_ai_db < backup.sql
```

### التحديثات

```bash
# تحديث الصور
docker-compose pull

# إعادة البناء
docker-compose build --no-cache

# إعادة التشغيل
docker-compose down && docker-compose up -d
```

---

## 📈 الإحصائيات

### حجم المشروع

| المكون | العدد/الحجم |
|--------|-------------|
| Backend APIs | 100+ |
| Frontend Components | 20+ |
| Database Tables | 35+ |
| AI Models | 11 |
| Test Coverage | 85%+ |
| Documentation Pages | 60+ |
| Lines of Code | 40,000+ |
| Docker Images | 8 |

---

## 🤝 المساهمة

نرحب بالمساهمات! الرجاء:

1. Fork المشروع
2. إنشاء branch للميزة الجديدة
3. Commit التغييرات
4. Push إلى Branch
5. فتح Pull Request

---

## 📝 الترخيص

هذا المشروع مرخص تحت MIT License.

---

## 📞 الدعم

- 📧 Email: support@medical-ai.com
- 📚 Documentation: http://localhost:8000/docs
- 🐛 Issues: GitHub Issues

---

## 🎯 خارطة الطريق

### المخطط للإصدارات القادمة

- [ ] دعم المزيد من اللغات
- [ ] تطبيق Mobile (iOS/Android)
- [ ] تكامل مع PACS Systems
- [ ] AI Explainability (XAI)
- [ ] Federated Learning
- [ ] Blockchain Integration

---

## ✅ الحالة

**النظام مكتمل 100% وجاهز للإنتاج! 🚀**

- ✅ Backend كامل
- ✅ Frontend كامل
- ✅ Database كامل
- ✅ Docker Setup كامل
- ✅ Documentation كاملة
- ✅ Tests كاملة
- ✅ Security كاملة
- ✅ Monitoring كامل

---

**تم التطوير بواسطة فريق Medical AI System 🏥**
