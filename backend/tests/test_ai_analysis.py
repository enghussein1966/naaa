"""
Test suite for AI analysis endpoints and services
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import sys
import os

# Add backend to path
backend_path = os.path.join(os.path.dirname(__file__), '..')
sys.path.append(backend_path)

from backend.app import app
from backend.services.ai_analysis_service import AIAnalysisService
from backend.modules.registry import module_registry


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


@pytest.fixture
def mock_ai_service():
    """Mock AI analysis service for testing"""
    with patch(
        'backend.services.ai_analysis_service.ai_service'
    ) as mock_service:
        yield mock_service


def test_health_endpoint(client):
    """Test the health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'ok'


def test_models_info_endpoint(client):
    """Test the models info endpoint"""
    response = client.get('/api/models/info')
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'models' in data
    assert isinstance(data['models'], dict)


@patch('backend.services.ai_analysis_service.predict_disease_probability')
def test_basic_analysis_endpoint(mock_predict, client):
    """Test the basic analysis endpoint"""
    # Mock the prediction function
    mock_result = {
        'ensemble_probability': 0.75,
        'individual_predictions': {
            'logistic': 0.7,
            'random_forest': 0.8
        },
        'confidence': 0.85,
        'recommendation': {
            'urgency': 'medium',
            'action': 'see doctor soon',
            'follow_up': 'within a week'
        }
    }
    mock_predict.return_value = mock_result
    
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
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'analysis' in data


@patch('backend.services.ai_analysis_service.analyze_medical_image')
def test_image_analysis_endpoint(mock_analyze, client):
    """Test the image analysis endpoint"""
    # Mock the analysis function
    mock_result = {
        'abnormality_probability': 0.3,
        'classification': 'normal',
        'confidence': 0.7,
        'details': 'No significant abnormalities detected'
    }
    mock_analyze.return_value = mock_result
    
    test_data = {
        'image': (
            'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAA'
            'AAFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=='
        )
    }
    
    response = client.post('/api/analyze/image', json=test_data)
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'analysis' in data


@patch('backend.services.ai_analysis_service.analyze_time_series')
def test_time_series_analysis_endpoint(mock_analyze, client):
    """Test the time series analysis endpoint"""
    # Mock the analysis function
    mock_result = {
        'future_trend': 0.6,
        'trend_direction': 'upward',
        'stability_score': 0.8,
        'recommendations': 'Trend is improving'
    }
    mock_analyze.return_value = mock_result
    
    test_data = {
        'time_values': [100, 102, 105, 103, 107, 109, 112]
    }
    
    response = client.post('/api/analyze/timeseries', json=test_data)
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'analysis' in data


@patch('backend.services.ai_analysis_service.detect_anomalies')
def test_anomaly_detection_endpoint(mock_detect, client):
    """Test the anomaly detection endpoint"""
    # Mock the detection function
    mock_result = {
        'anomaly_detected': False,
        'anomaly_indices': [],
        'anomaly_scores': [],
        'severity': 'low',
        'recommendations': 'All values within normal range'
    }
    mock_detect.return_value = mock_result
    
    test_data = {
        'values': [100, 102, 105, 103, 107, 109, 112]
    }
    
    response = client.post('/api/analyze/anomaly', json=test_data)
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'analysis' in data


def test_module_registry():
    """Test the module registry functionality"""
    # Test registering a module
    def dummy_analyze(data, **kwargs):
        return {'result': 'dummy analysis'}
    
    module_registry.register_module(
        name='dummy_module',
        description='A dummy analysis module for testing',
        analyze_function=dummy_analyze,
        supported_inputs=['text', 'numeric'],
        version='1.0.0'
    )
    
    # Test getting the module
    module = module_registry.get_module('dummy_module')
    assert module is not None
    assert module['name'] == 'dummy_module'
    assert module['description'] == 'A dummy analysis module for testing'
    
    # Test getting all modules
    all_modules = module_registry.get_all_modules()
    assert 'dummy_module' in all_modules
    
    # Test getting modules by input type
    text_modules = module_registry.get_modules_by_input_type('text')
    assert len(text_modules) > 0
    
    # Test analyzing with module
    result = module_registry.analyze_with_module(
        'dummy_module',
        'test input data'
    )
    assert result['success'] is True
    assert 'result' in result['result']


def test_ai_analysis_service():
    """Test the AI analysis service"""
    service = AIAnalysisService()
    
    # Test getting available modules
    modules = service.get_available_modules()
    assert isinstance(modules, dict)
    
    # Test analyzing with a non-existent module
    result = service.analyze_with_module('nonexistent_module', 'test data')
    assert result['success'] is False
    assert 'error' in result