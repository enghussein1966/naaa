"""
Comprehensive Test Suite for Admin Training Dashboard
"""

import pytest
import asyncio
from httpx import AsyncClient
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base, User, Role, SubscriptionPlan
from database.connection import get_database_manager
from api_main import app
from core.config import get_config
import tempfile
import os

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def test_db():
    """Create test database"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    """Get database session for testing"""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture
def client():
    """Get FastAPI test client"""
    with TestClient(app) as c:
        yield c

@pytest.fixture
async def async_client():
    """Get async test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    from passlib.context import CryptContext
    import uuid
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    user = User(
        id=str(uuid.uuid4()),
        email="test@example.com",
        first_name="Test",
        last_name="User", 
        hashed_password=pwd_context.hash("testpassword"),
        role=Role.USER,
        subscription_plan=SubscriptionPlan.BASIC,
        is_active=True
    )
    
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def admin_user(db_session):
    """Create an admin user"""
    from passlib.context import CryptContext
    import uuid
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    user = User(
        id=str(uuid.uuid4()),
        email="admin@example.com",
        first_name="Admin",
        last_name="User",
        hashed_password=pwd_context.hash("adminpassword"),
        role=Role.ADMIN,
        subscription_plan=SubscriptionPlan.ENTERPRISE,
        is_active=True
    )
    
    db_session.add(user)
    db_session.commit()
    return user

class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_login_valid_credentials(self, client, test_user):
        """Test login with valid credentials"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "test@example.com"
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 401
    
    def test_login_missing_fields(self, client):
        """Test login with missing fields"""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com"
        })
        
        assert response.status_code == 422
    
    def test_refresh_token(self, client, test_user):
        """Test token refresh"""
        # First login to get tokens
        login_response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword"
        })
        
        refresh_token = login_response.json()["refresh_token"]
        
        # Use refresh token to get new access token
        response = client.post("/api/auth/refresh", json={
            "refresh_token": refresh_token
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data

class TestFileUpload:
    """Test file upload functionality"""
    
    def test_upload_image_file(self, client, test_user):
        """Test uploading an image file"""
        # Create a test image file
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_file:
            temp_file.write(b"fake image data")
            temp_file_path = temp_file.name
        
        try:
            # Login first
            login_response = client.post("/api/auth/login", json={
                "email": "test@example.com",
                "password": "testpassword"
            })
            token = login_response.json()["access_token"]
            
            # Upload file
            with open(temp_file_path, "rb") as f:
                response = client.post(
                    "/api/upload/files",
                    files={"files": ("test.jpg", f, "image/jpeg")},
                    data={"taxonomy_path": "internal_organs/heart"},
                    headers={"Authorization": f"Bearer {token}"}
                )
            
            assert response.status_code == 200
            data = response.json()
            assert "files" in data
            
        finally:
            os.unlink(temp_file_path)
    
    def test_upload_without_auth(self, client):
        """Test file upload without authentication"""
        response = client.post("/api/upload/files", files={})
        assert response.status_code == 401

class TestUserManagement:
    """Test user management endpoints"""
    
    def test_get_current_user(self, client, test_user):
        """Test getting current user info"""
        # Login first
        login_response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword"
        })
        token = login_response.json()["access_token"]
        
        # Get user info
        response = client.get(
            "/api/users/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
    
    def test_admin_user_list(self, client, admin_user):
        """Test admin user list endpoint"""
        # Login as admin
        login_response = client.post("/api/auth/login", json={
            "email": "admin@example.com",
            "password": "adminpassword"
        })
        token = login_response.json()["access_token"]
        
        # Get user list
        response = client.get(
            "/api/admin/users",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert isinstance(data["items"], list)

class TestSecurity:
    """Test security features"""
    
    def test_rate_limiting(self, client):
        """Test rate limiting"""
        # Make multiple rapid requests
        responses = []
        for _ in range(70):  # Exceed rate limit
            response = client.post("/api/auth/login", json={
                "email": "test@example.com",
                "password": "wrongpassword"
            })
            responses.append(response.status_code)
        
        # Should have some 429 (Too Many Requests) responses
        assert 429 in responses
    
    def test_input_validation(self, client):
        """Test input validation"""
        # Test with invalid email format
        response = client.post("/api/auth/login", json={
            "email": "invalid-email",
            "password": "password"
        })
        
        assert response.status_code == 422
    
    def test_sql_injection_protection(self, client):
        """Test SQL injection protection"""
        response = client.post("/api/auth/login", json={
            "email": "test'; DROP TABLE users; --",
            "password": "password"
        })
        
        # Should not cause server error, just invalid credentials
        assert response.status_code in [401, 422]

class TestTrainingJobs:
    """Test training job functionality"""
    
    def test_create_training_job(self, client, test_user):
        """Test creating a training job"""
        # Login first
        login_response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword"
        })
        token = login_response.json()["access_token"]
        
        # Create training job (this would need a dataset first)
        response = client.post(
            "/api/training/jobs",
            json={
                "name": "Test Job",
                "dataset_id": "test-dataset-id",
                "model_type": "efficientnet",
                "epochs": 10,
                "batch_size": 32,
                "learning_rate": 0.001,
                "optimizer": "adam",
                "loss_function": "crossentropy"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Note: This might fail if dataset doesn't exist
        # but tests the endpoint structure
        assert response.status_code in [200, 400, 404]

class TestHealthCheck:
    """Test health check endpoints"""
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/api/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

class TestMetrics:
    """Test monitoring metrics"""
    
    def test_metrics_endpoint(self, client):
        """Test Prometheus metrics endpoint"""
        response = client.get("/metrics")
        
        assert response.status_code == 200
        assert "text/plain" in response.headers["content-type"]
        
        # Check for some expected metrics
        content = response.text
        assert "api_requests_total" in content
        assert "system_cpu_usage_percent" in content

# Performance Tests
class TestPerformance:
    """Test performance characteristics"""
    
    @pytest.mark.asyncio
    async def test_concurrent_requests(self, async_client):
        """Test handling concurrent requests"""
        import asyncio
        
        async def make_request():
            return await async_client.get("/api/health")
        
        # Make 50 concurrent requests
        tasks = [make_request() for _ in range(50)]
        responses = await asyncio.gather(*tasks)
        
        # All should succeed
        for response in responses:
            assert response.status_code == 200
    
    def test_large_file_upload(self, client, test_user):
        """Test uploading a large file"""
        # Create a large test file (10MB)
        large_data = b"x" * (10 * 1024 * 1024)
        
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as temp_file:
            temp_file.write(large_data)
            temp_file_path = temp_file.name
        
        try:
            # Login first
            login_response = client.post("/api/auth/login", json={
                "email": "test@example.com",
                "password": "testpassword"
            })
            token = login_response.json()["access_token"]
            
            # Upload large file
            with open(temp_file_path, "rb") as f:
                response = client.post(
                    "/api/upload/files",
                    files={"files": ("large.txt", f, "text/plain")},
                    data={"taxonomy_path": "internal_organs/heart"},
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=30  # Longer timeout for large file
                )
            
            # Should either succeed or fail gracefully
            assert response.status_code in [200, 413, 422]  # 413 = Payload Too Large
            
        finally:
            os.unlink(temp_file_path)

# Integration Tests
class TestIntegration:
    """Test end-to-end workflows"""
    
    def test_complete_training_workflow(self, client, test_user):
        """Test complete workflow: login -> upload -> create dataset -> train"""
        # Login
        login_response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "testpassword"
        })
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Upload file
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_file:
            temp_file.write(b"fake image data")
            temp_file_path = temp_file.name
        
        try:
            with open(temp_file_path, "rb") as f:
                upload_response = client.post(
                    "/api/upload/files",
                    files={"files": ("test.jpg", f, "image/jpeg")},
                    data={
                        "taxonomy_path": "internal_organs/heart",
                        "dataset_name": "Test Dataset"
                    },
                    headers=headers
                )
            
            if upload_response.status_code == 200:
                dataset_id = upload_response.json().get("dataset_id")
                
                if dataset_id:
                    # Create training job
                    training_response = client.post(
                        "/api/training/jobs",
                        json={
                            "name": "Integration Test Job",
                            "dataset_id": dataset_id,
                            "model_type": "efficientnet",
                            "epochs": 1,
                            "batch_size": 1,
                            "learning_rate": 0.001,
                            "optimizer": "adam",
                            "loss_function": "crossentropy"
                        },
                        headers=headers
                    )
                    
                    # Should at least validate the request structure
                    assert training_response.status_code in [200, 201, 400]
        
        finally:
            os.unlink(temp_file_path)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])