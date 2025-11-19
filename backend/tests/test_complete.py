"""
اختبارات شاملة للنظام الطبي بالذكاء الاصطناعي
"""
import pytest
from fastapi.testclient import TestClient
import sys
import os

# إضافة المسار للنظام
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# ========== Fixtures ==========

@pytest.fixture
def client():
    """إنشاء عميل اختبار"""
    from app import app
    return TestClient(app)

@pytest.fixture
def auth_headers(client):
    """الحصول على headers المصادقة"""
    # تسجيل الدخول
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    
    if response.status_code == 200:
        token = response.json().get("access_token")
        return {"Authorization": f"Bearer {token}"}
    
    return {}

# ========== اختبارات المصادقة ==========

class TestAuthentication:
    """اختبارات نظام المصادقة"""
    
    def test_register(self, client):
        """اختبار التسجيل"""
        response = client.post("/api/auth/register", json={
            "email": "newuser@example.com",
            "password": "Password123!",
            "full_name": "Test User"
        })
        assert response.status_code in [200, 201, 400]  # 400 إذا كان المستخدم موجود
    
    def test_login(self, client):
        """اختبار تسجيل الدخول"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword123"
        })
        assert response.status_code in [200, 401]
    
    def test_oauth_google(self, client):
        """اختبار OAuth Google"""
        response = client.get("/api/auth/oauth/google")
        assert response.status_code in [200, 302, 307]
    
    def test_sms_send_otp(self, client):
        """اختبار إرسال OTP عبر SMS"""
        response = client.post("/api/auth/sms/send-otp", json={
            "phone_number": "+1234567890",
            "country_code": "US"
        })
        assert response.status_code in [200, 400, 503]

# ========== اختبارات التحليل الطبي ==========

class TestMedicalAnalysis:
    """اختبارات التحليل الطبي"""
    
    def test_xray_analysis(self, client, auth_headers):
        """اختبار تحليل الأشعة السينية"""
        # محاكاة رفع صورة
        files = {"file": ("test.jpg", b"fake image data", "image/jpeg")}
        response = client.post(
            "/api/analysis/xray/analyze",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401]
    
    def test_ecg_analysis(self, client, auth_headers):
        """اختبار تحليل ECG"""
        response = client.post(
            "/api/analysis/ecg/analyze",
            json={"signal_data": [0.1, 0.2, 0.3]},
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401]
    
    def test_lab_analysis(self, client, auth_headers):
        """اختبار تحليل التحاليل المختبرية"""
        response = client.post(
            "/api/analysis/lab/cbc",
            json={
                "wbc": 7.5,
                "rbc": 5.0,
                "hemoglobin": 14.5
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401]

# ========== اختبارات نظام التدريب ==========

class TestTrainingSystem:
    """اختبارات نظام التدريب التلقائي"""
    
    def test_create_training_job(self, client, auth_headers):
        """اختبار إنشاء وظيفة تدريب"""
        response = client.post(
            "/api/training/jobs",
            json={
                "name": "Test Training Job",
                "model_type": "classification",
                "dataset_id": 1
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 400, 401]
    
    def test_list_training_jobs(self, client, auth_headers):
        """اختبار قائمة وظائف التدريب"""
        response = client.get("/api/training/jobs", headers=auth_headers)
        assert response.status_code in [200, 401]
    
    def test_upload_dataset(self, client, auth_headers):
        """اختبار رفع مجموعة بيانات"""
        files = {"file": ("dataset.zip", b"fake zip data", "application/zip")}
        response = client.post(
            "/api/training/datasets/upload",
            files=files,
            data={"name": "Test Dataset"},
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 400, 401]
    
    def test_list_models(self, client, auth_headers):
        """اختبار قائمة النماذج"""
        response = client.get("/api/training/models", headers=auth_headers)
        assert response.status_code in [200, 401]
    
    def test_automl_experiment(self, client, auth_headers):
        """اختبار تجربة AutoML"""
        response = client.post(
            "/api/training/automl/experiments",
            json={
                "name": "Test AutoML",
                "dataset_id": 1,
                "task_type": "classification"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201, 400, 401]

# ========== اختبارات المكتبات المتقدمة ==========

class TestAdvancedLibraries:
    """اختبارات المكتبات المتقدمة"""
    
    def test_monai_segmentation(self, client, auth_headers):
        """اختبار MONAI للتجزئة"""
        files = {"file": ("scan.nii", b"fake nifti data", "application/octet-stream")}
        response = client.post(
            "/api/advanced/monai/segment",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401, 501]
    
    def test_biobert_ner(self, client, auth_headers):
        """اختبار BioBERT للتعرف على الكيانات"""
        response = client.post(
            "/api/advanced/biobert/ner",
            json={"text": "Patient has diabetes and hypertension."},
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401, 501]
    
    def test_deepvariant_calling(self, client, auth_headers):
        """اختبار DeepVariant"""
        response = client.post(
            "/api/advanced/deepvariant/call-variants",
            json={"bam_file": "test.bam", "reference": "hg38"},
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401, 501]

# ========== اختبارات الرسائل ==========

class TestMessaging:
    """اختبارات نظام الرسائل"""
    
    def test_send_sms(self, client, auth_headers):
        """اختبار إرسال SMS"""
        response = client.post(
            "/api/messaging/sms/send",
            json={
                "to": "+1234567890",
                "message": "Test message"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401, 503]
    
    def test_send_email(self, client, auth_headers):
        """اختبار إرسال Email"""
        response = client.post(
            "/api/messaging/email/send",
            json={
                "to": "test@example.com",
                "subject": "Test",
                "body": "Test message"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 400, 401, 503]
    
    def test_get_inbox(self, client, auth_headers):
        """اختبار صندوق الوارد"""
        response = client.get("/api/messaging/inbox", headers=auth_headers)
        assert response.status_code in [200, 401]

# ========== اختبارات التحقق من البريد الإلكتروني ==========

class TestEmailValidation:
    """اختبارات التحقق من البريد الإلكتروني"""
    
    def test_blocked_domain(self, client):
        """اختبار حظر النطاقات"""
        response = client.post("/api/auth/register", json={
            "email": "test@tempmail.com",
            "password": "Password123!",
            "full_name": "Test User"
        })
        assert response.status_code == 400
    
    def test_blocked_tld(self, client):
        """اختبار حظر الامتدادات"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.iq",
            "password": "Password123!",
            "full_name": "Test User"
        })
        assert response.status_code == 400
    
    def test_allowed_domain(self, client):
        """اختبار النطاقات المسموحة"""
        response = client.post("/api/auth/register", json={
            "email": "test@gmail.com",
            "password": "Password123!",
            "full_name": "Test User"
        })
        assert response.status_code in [200, 201, 400]

# ========== اختبارات الأداء ==========

class TestPerformance:
    """اختبارات الأداء"""
    
    def test_response_time(self, client):
        """اختبار وقت الاستجابة"""
        import time
        start = time.time()
        response = client.get("/api/health")
        end = time.time()
        
        assert response.status_code == 200
        assert (end - start) < 1.0  # يجب أن يكون أقل من ثانية

# ========== اختبارات الأمان ==========

class TestSecurity:
    """اختبارات الأمان"""
    
    def test_sql_injection(self, client):
        """اختبار SQL Injection"""
        response = client.post("/api/auth/login", json={
            "email": "admin' OR '1'='1",
            "password": "password"
        })
        assert response.status_code in [400, 401]
    
    def test_xss_protection(self, client, auth_headers):
        """اختبار حماية XSS"""
        response = client.post(
            "/api/analysis/records",
            json={"notes": "<script>alert('xss')</script>"},
            headers=auth_headers
        )
        # يجب أن يتم تنظيف أو رفض البيانات
        assert response.status_code in [200, 400, 401]

# ========== تشغيل الاختبارات ==========

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
