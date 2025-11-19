#!/usr/bin/env python3
"""
Test script for Medical AI Logistic Regression API
Tests all API endpoints to ensure they're working correctly
"""

import requests
import json
import time

def test_health_endpoint():
    """Test the health check endpoint"""
    print("🏥 Testing Health Endpoint...")
    try:
        response = requests.get('http://localhost:5000/api/health')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_prediction_endpoint():
    """Test the prediction endpoint"""
    print("\n🎯 Testing Prediction Endpoint...")
    try:
        # Test data for a high-risk patient
        test_data = {
            "age": 55,
            "glucose": 180,
            "bmi": 28,
            "blood_pressure": 145,
            "smoking": True,
            "family_history": True
        }
        
        response = requests.post(
            'http://localhost:5000/api/predict',
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Prediction successful:")
            print(f"   Patient ID: {data.get('patient_id')}")
            print(f"   Probability: {data['prediction']['probability']:.1%}")
            print(f"   Risk Level: {data['prediction']['risk_level']}")
            print(f"   Recommendation: {data['prediction']['recommendation']}")
            return True
        else:
            print(f"❌ Prediction failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        return False

def test_patients_endpoint():
    """Test the patients endpoint"""
    print("\n📋 Testing Patients Endpoint...")
    try:
        response = requests.get('http://localhost:5000/api/patients')
        if response.status_code == 200:
            data = response.json()
            patients = data.get('patients', [])
            print(f"✅ Retrieved {len(patients)} patients")
            if patients:
                print(f"   First patient: {patients[0]['patient_id']}")
            return True
        else:
            print(f"❌ Patients endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Patients endpoint error: {e}")
        return False

def test_coefficients_endpoint():
    """Test the model coefficients endpoint"""
    print("\n📊 Testing Model Coefficients Endpoint...")
    try:
        response = requests.get('http://localhost:5000/api/model/coefficients')
        if response.status_code == 200:
            data = response.json()
            coefficients = data.get('coefficients', {})
            print(f"✅ Retrieved model coefficients:")
            if 'features' in coefficients:
                for feature, coef_data in coefficients['features'].items():
                    print(f"   {feature}: {coef_data['coefficient']:.3f} (OR: {coef_data['odds_ratio']:.3f})")
            return True
        else:
            print(f"❌ Coefficients endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Coefficients endpoint error: {e}")
        return False

def test_performance_endpoint():
    """Test the model performance endpoint"""
    print("\n📈 Testing Model Performance Endpoint...")
    try:
        response = requests.get('http://localhost:5000/api/model/performance')
        if response.status_code == 200:
            data = response.json()
            performance = data.get('performance', {})
            print(f"✅ Retrieved model performance:")
            print(f"   Accuracy: {performance.get('accuracy', 'N/A')}")
            print(f"   Precision: {performance.get('precision', 'N/A')}")
            print(f"   Recall: {performance.get('recall', 'N/A')}")
            print(f"   AUC: {performance.get('auc_score', 'N/A')}")
            return True
        else:
            print(f"❌ Performance endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Performance endpoint error: {e}")
        return False

def test_statistics_endpoint():
    """Test the statistics endpoint"""
    print("\n📊 Testing Statistics Endpoint...")
    try:
        response = requests.get('http://localhost:5000/api/statistics')
        if response.status_code == 200:
            data = response.json()
            stats = data.get('statistics', {})
            print(f"✅ Retrieved statistics:")
            print(f"   Total Patients: {stats.get('total_patients', 'N/A')}")
            print(f"   High Risk: {stats.get('high_risk_patients', 'N/A')}")
            print(f"   Medium Risk: {stats.get('medium_risk_patients', 'N/A')}")
            print(f"   Low Risk: {stats.get('low_risk_patients', 'N/A')}")
            print(f"   Average Age: {stats.get('average_age', 'N/A')}")
            print(f"   Average Glucose: {stats.get('average_glucose', 'N/A')}")
            return True
        else:
            print(f"❌ Statistics endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Statistics endpoint error: {e}")
        return False

def test_multiple_predictions():
    """Test multiple predictions with different risk levels"""
    print("\n🧪 Testing Multiple Predictions...")
    
    test_cases = [
        {
            "name": "High Risk Patient",
            "data": {
                "age": 65,
                "glucose": 200,
                "bmi": 32,
                "blood_pressure": 160,
                "smoking": True,
                "family_history": True
            }
        },
        {
            "name": "Medium Risk Patient",
            "data": {
                "age": 45,
                "glucose": 140,
                "bmi": 26,
                "blood_pressure": 130,
                "smoking": False,
                "family_history": True
            }
        },
        {
            "name": "Low Risk Patient",
            "data": {
                "age": 30,
                "glucose": 90,
                "bmi": 22,
                "blood_pressure": 110,
                "smoking": False,
                "family_history": False
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n   Test {i}: {test_case['name']}")
        try:
            response = requests.post(
                'http://localhost:5000/api/predict',
                json=test_case['data'],
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                data = response.json()
                prediction = data['prediction']
                print(f"     ✅ Probability: {prediction['probability']:.1%}")
                print(f"     ✅ Risk Level: {prediction['risk_level']}")
            else:
                print(f"     ❌ Failed: {response.status_code}")
        except Exception as e:
            print(f"     ❌ Error: {e}")

def main():
    """Run all API tests"""
    print("🧬 Medical AI API Test Suite")
    print("=" * 50)
    
    # Wait a moment for server to start
    print("⏳ Waiting for server to be ready...")
    time.sleep(3)
    
    # Test all endpoints
    tests = [
        test_health_endpoint,
        test_prediction_endpoint,
        test_patients_endpoint,
        test_coefficients_endpoint,
        test_performance_endpoint,
        test_statistics_endpoint,
        test_multiple_predictions
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")
    
    print("\n🔗 API Endpoints Summary:")
    print("   Health Check: GET /api/health")
    print("   Predict: POST /api/predict")
    print("   Patients: GET /api/patients")
    print("   Coefficients: GET /api/model/coefficients")
    print("   Performance: GET /api/model/performance")
    print("   Statistics: GET /api/statistics")

if __name__ == "__main__":
    main() 