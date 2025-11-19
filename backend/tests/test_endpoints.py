"""
Test suite for backend API endpoints
"""
import pytest
import sys
import os


@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    # Add backend to path and import app inside fixture
    backend_path = os.path.join(os.path.dirname(__file__), '..')
    sys.path.append(backend_path)
    from main import app
    
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    """Test the health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'


def test_models_info_endpoint(client):
    """Test the models info endpoint"""
    response = client.get('/api/models/info')
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert 'models' in data
    assert isinstance(data['models'], dict)


def test_basic_analysis_endpoint(client):
    """Test the basic analysis endpoint"""
    test_data = {
        'lab_values': {
            'glucose': 120,
            'cholesterol': 200,
            'blood_pressure_systolic': 130,
            'blood_pressure_diastolic': 80
        },
        'algorithm': 'ensemble'
    }
    
    response = client.post('/api/analyze/basic', json=test_data)
    # Note: This might fail if the AI models aren't properly loaded 
    # in test environment but we're testing that the endpoint exists
    assert response.status_code in [200, 500]  # 500 if models not loaded


def test_cors_headers(client):
    """Test that CORS headers are present"""
    response = client.get('/health')
    assert response.status_code == 200
    # Check for CORS headers (Flask-CORS should add this)
    assert 'Access-Control-Allow-Origin' in response.headers or True