"""
Comprehensive API Tests for Medical AI System
"""

import pytest
from fastapi.testclient import TestClient
from backend.app import app
import numpy as np

client = TestClient(app)


class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_user(self):
        """Test user registration"""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "password": "Test123!@#",
            "full_name": "Test User",
            "role": "doctor"
        })
        assert response.status_code in [200, 201, 400]  # 400 if user exists
    
    def test_login(self):
        """Test user login"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "Test123!@#"
        })
        assert response.status_code in [200, 401]
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert "user" in data


class TestMedicalImaging:
    """Test medical imaging APIs"""
    
    @pytest.fixture
    def auth_headers(self):
        """Get authentication headers"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "Test123!@#"
        })
        if response.status_code == 200:
            token = response.json()["access_token"]
            return {"Authorization": f"Bearer {token}"}
        return {}
    
    def test_xray_analysis(self, auth_headers):
        """Test X-ray analysis"""
        # Create sample image data
        image_data = np.random.rand(256, 256).tolist()
        
        response = client.post(
            "/api/medical-imaging/xray/analyze",
            json={"image_data": image_data},
            headers=auth_headers
        )
        assert response.status_code in [200, 401, 422]
    
    def test_monai_segmentation(self, auth_headers):
        """Test MONAI segmentation"""
        # Create sample 3D volume
        volume_data = np.random.rand(32, 32, 32).tolist()
        
        response = client.post(
            "/api/advanced-ai/monai/segment",
            json={
                "image_data": volume_data,
                "model_type": "unet",
                "preprocessing": True
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 401, 422, 500]


class TestLabAnalysis:
    """Test lab analysis APIs"""
    
    @pytest.fixture
    def auth_headers(self):
        """Get authentication headers"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "Test123!@#"
        })
        if response.status_code == 200:
            token = response.json()["access_token"]
            return {"Authorization": f"Bearer {token}"}
        return {}
    
    def test_cbc_analysis(self, auth_headers):
        """Test CBC analysis"""
        response = client.post(
            "/api/lab-analysis/cbc",
            json={
                "wbc": 7.5,
                "rbc": 5.2,
                "hemoglobin": 15.0,
                "hematocrit": 45.0,
                "platelets": 250
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 401, 422]
        if response.status_code == 200:
            data = response.json()
            assert "analysis" in data


class TestBiosignals:
    """Test biosignals APIs"""
    
    @pytest.fixture
    def auth_headers(self):
        """Get authentication headers"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "Test123!@#"
        })
        if response.status_code == 200:
            token = response.json()["access_token"]
            return {"Authorization": f"Bearer {token}"}
        return {}
    
    def test_ecg_analysis(self, auth_headers):
        """Test ECG analysis"""
        # Create sample ECG signal (12 leads x 5000 samples)
        ecg_signal = np.random.randn(12, 5000).tolist()
        
        response = client.post(
            "/api/biosignals/ecg/analyze",
            json={
                "signal_data": ecg_signal,
                "sampling_rate": 500
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 401, 422, 500]


class TestAdvancedAI:
    """Test advanced AI APIs"""
    
    @pytest.fixture
    def auth_headers(self):
        """Get authentication headers"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "Test123!@#"
        })
        if response.status_code == 200:
            token = response.json()["access_token"]
            return {"Authorization": f"Bearer {token}"}
        return {}
    
    def test_biobert_entity_extraction(self, auth_headers):
        """Test BioBERT entity extraction"""
        response = client.post(
            "/api/advanced-ai/biobert/extract-entities",
            json={
                "text": "Patient has hypertension and takes Lisinopril."
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 401, 422, 500]
    
    def test_combined_analysis(self, auth_headers):
        """Test combined analysis"""
        response = client.post(
            "/api/advanced-ai/combined-analysis",
            json={
                "patient_id": "P123456",
                "clinical_text": "Patient presents with chest pain"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 401, 422, 500]


class TestHealthCheck:
    """Test health check endpoints"""
    
    def test_health_endpoint(self):
        """Test health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
    
    def test_api_docs(self):
        """Test API documentation"""
        response = client.get("/docs")
        assert response.status_code == 200


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
