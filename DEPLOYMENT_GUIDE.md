# 🚀 دليل النشر الشامل - Medical AI Ultimate Production

**الإصدار:** 3.0.0 - Production Ready  
**المطور:** Manus AI  
**التاريخ:** نوفمبر 2024

---

## 📋 المحتويات

1. [المتطلبات](#المتطلبات)
2. [الإعداد الأولي](#الإعداد-الأولي)
3. [التكوين](#التكوين)
4. [النشر باستخدام Docker](#النشر-باستخدام-docker)
5. [النشر اليدوي](#النشر-اليدوي)
6. [الأمان](#الأمان)
7. [المراقبة](#المراقبة)
8. [النسخ الاحتياطي](#النسخ-الاحتياطي)
9. [استكشاف الأخطاء](#استكشاف-الأخطاء)

---

## 💻 المتطلبات

### متطلبات الأجهزة (الحد الأدنى)

| المكون | الحد الأدنى | الموصى به |
|--------|-------------|-----------|
| **CPU** | 4 cores | 8+ cores |
| **RAM** | 16 GB | 32+ GB |
| **Storage** | 100 GB SSD | 500+ GB NVMe SSD |
| **GPU** | - | NVIDIA GPU (8+ GB VRAM) |
| **Network** | 100 Mbps | 1 Gbps |

### متطلبات البرمجيات

- **نظام التشغيل**: Ubuntu 22.04 LTS أو أحدث
- **Docker**: 24.0+ مع Docker Compose
- **Python**: 3.11+
- **Node.js**: 18+
- **PostgreSQL**: 15+
- **Redis**: 7+
- **Nginx**: 1.24+

---

## 🔧 الإعداد الأولي

### 1. تثبيت Docker و Docker Compose

```bash
# تحديث النظام
sudo apt update && sudo apt upgrade -y

# تثبيت المتطلبات
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# إضافة مفتاح Docker GPG
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# إضافة مستودع Docker
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# تثبيت Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# إضافة المستخدم إلى مجموعة Docker
sudo usermod -aG docker $USER
newgrp docker

# التحقق من التثبيت
docker --version
docker compose version
```

### 2. تحميل المشروع

```bash
# استنساخ المستودع أو فك ضغط الملف
cd /opt
sudo mkdir medical-ai
sudo chown $USER:$USER medical-ai
cd medical-ai

# فك ضغط الملف
unzip mano-production.zip
cd mano-production
```

### 3. إنشاء المجلدات الضرورية

```bash
# إنشاء المجلدات
mkdir -p logs uploads models data checkpoints backups nginx/ssl

# تعيين الصلاحيات
chmod 755 logs uploads models data checkpoints backups
```

---

## ⚙️ التكوين

### 1. تكوين البيئة

نسخ ملف البيئة وتعديله:

```bash
cp .env.production .env
nano .env
```

**المتغيرات الأساسية التي يجب تغييرها:**

```bash
# Database
DATABASE_URL=postgresql://your_user:your_strong_password@postgres:5432/medical_ai_db

# JWT Secret (استخدم مولد عشوائي قوي)
SECRET_KEY=$(openssl rand -hex 32)

# CORS Origins (أضف نطاقك)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Email Configuration
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 2. تكوين SSL/TLS

#### استخدام Let's Encrypt (موصى به)

```bash
# تثبيت Certbot
sudo apt install -y certbot

# الحصول على شهادة SSL
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# نسخ الشهادات
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/key.pem
sudo chown $USER:$USER nginx/ssl/*.pem
```

#### استخدام شهادة ذاتية التوقيع (للتطوير فقط)

```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout nginx/ssl/key.pem \
  -out nginx/ssl/cert.pem \
  -subj "/C=US/ST=State/L=City/O=Organization/CN=yourdomain.com"
```

### 3. تكوين قاعدة البيانات

تعديل ملف `docker-compose.production.yml`:

```yaml
postgres:
  environment:
    POSTGRES_USER: your_secure_user
    POSTGRES_PASSWORD: your_very_strong_password_here
    POSTGRES_DB: medical_ai_db
```

---

## 🐳 النشر باستخدام Docker

### 1. بناء الصور

```bash
# بناء جميع الصور
docker compose -f docker-compose.production.yml build

# أو بناء صورة محددة
docker compose -f docker-compose.production.yml build backend
docker compose -f docker-compose.production.yml build frontend
```

### 2. تشغيل الخدمات

```bash
# تشغيل جميع الخدمات
docker compose -f docker-compose.production.yml up -d

# التحقق من الحالة
docker compose -f docker-compose.production.yml ps

# عرض السجلات
docker compose -f docker-compose.production.yml logs -f
```

### 3. تهيئة قاعدة البيانات

```bash
# تطبيق الترحيلات
docker compose -f docker-compose.production.yml exec backend alembic upgrade head

# إنشاء مستخدم مدير
docker compose -f docker-compose.production.yml exec backend python -m backend.scripts.create_admin
```

### 4. التحقق من التشغيل

```bash
# فحص صحة النظام
curl http://localhost:8000/health

# الوصول إلى الواجهة
# افتح المتصفح: https://yourdomain.com

# الوصول إلى التوثيق
# افتح المتصفح: https://yourdomain.com/docs
```

---

## 🔐 الأمان

### 1. جدار الحماية

```bash
# تفعيل UFW
sudo ufw enable

# السماح بـ SSH
sudo ufw allow 22/tcp

# السماح بـ HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# التحقق من الحالة
sudo ufw status
```

### 2. تحديث النظام

```bash
# إعداد التحديثات التلقائية
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 3. تأمين PostgreSQL

```bash
# الاتصال بقاعدة البيانات
docker compose -f docker-compose.production.yml exec postgres psql -U your_user -d medical_ai_db

# تغيير كلمة المرور
ALTER USER your_user WITH PASSWORD 'new_strong_password';

# إنشاء مستخدم للقراءة فقط
CREATE USER readonly_user WITH PASSWORD 'readonly_password';
GRANT CONNECT ON DATABASE medical_ai_db TO readonly_user;
GRANT USAGE ON SCHEMA public TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
```

---

## 📊 المراقبة

### 1. الوصول إلى Prometheus

```
URL: http://your-server-ip:9090
```

### 2. الوصول إلى Grafana

```
URL: http://your-server-ip:3001
Username: admin
Password: (انظر .env.production)
```

### 3. إعداد التنبيهات

إنشاء ملف `monitoring/alerts/api_alerts.yml`:

```yaml
groups:
  - name: api_alerts
    interval: 30s
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors per second"

      - alert: HighResponseTime
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time"
          description: "95th percentile response time is {{ $value }} seconds"
```

---

## 💾 النسخ الاحتياطي

### 1. النسخ الاحتياطي التلقائي

النظام يقوم بنسخ احتياطي تلقائي يوميًا. للتحقق:

```bash
# عرض النسخ الاحتياطية
ls -lh backups/

# استعادة من نسخة احتياطية
docker compose -f docker-compose.production.yml exec postgres \
  psql -U your_user -d medical_ai_db < backups/backup_2024-11-18.sql
```

### 2. النسخ الاحتياطي اليدوي

```bash
# نسخ احتياطي لقاعدة البيانات
docker compose -f docker-compose.production.yml exec postgres \
  pg_dump -U your_user medical_ai_db > backups/manual_backup_$(date +%Y%m%d_%H%M%S).sql

# نسخ احتياطي للملفات المرفوعة
tar -czf backups/uploads_$(date +%Y%m%d_%H%M%S).tar.gz uploads/

# نسخ احتياطي للنماذج
tar -czf backups/models_$(date +%Y%m%d_%H%M%S).tar.gz models/
```

---

## 🔧 استكشاف الأخطاء

### المشكلة: الخدمات لا تبدأ

```bash
# التحقق من السجلات
docker compose -f docker-compose.production.yml logs

# إعادة بناء الصور
docker compose -f docker-compose.production.yml build --no-cache

# إعادة تشغيل الخدمات
docker compose -f docker-compose.production.yml restart
```

### المشكلة: خطأ في الاتصال بقاعدة البيانات

```bash
# التحقق من حالة PostgreSQL
docker compose -f docker-compose.production.yml exec postgres pg_isready

# التحقق من الاتصال
docker compose -f docker-compose.production.yml exec backend \
  python -c "from backend.database import engine; print(engine.connect())"
```

### المشكلة: بطء في الأداء

```bash
# التحقق من استخدام الموارد
docker stats

# تنظيف الصور غير المستخدمة
docker system prune -a

# زيادة موارد Docker
# تعديل /etc/docker/daemon.json
```

---

## 📈 التحسين

### 1. تحسين PostgreSQL

تعديل `postgresql.conf`:

```conf
shared_buffers = 4GB
effective_cache_size = 12GB
maintenance_work_mem = 1GB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
work_mem = 10MB
min_wal_size = 1GB
max_wal_size = 4GB
```

### 2. تحسين Nginx

```nginx
worker_processes auto;
worker_connections 4096;
keepalive_timeout 65;
client_max_body_size 100M;
```

---

## 🎯 الخلاصة

تم إعداد نظام إنتاج كامل ومتكامل يتضمن:

✅ **نشر آمن** مع Docker Compose  
✅ **مصادقة JWT** محسّنة  
✅ **قاعدة بيانات** PostgreSQL مع نسخ احتياطي  
✅ **مراقبة** شاملة مع Prometheus و Grafana  
✅ **تسجيل** متقدم للأحداث  
✅ **CI/CD** مع GitHub Actions  
✅ **SSL/TLS** للاتصال الآمن  

**النظام جاهز للإنتاج 100%! 🚀**

---

**تم التطوير بواسطة: Manus AI**  
**للدعم: support@medical-ai.com**
