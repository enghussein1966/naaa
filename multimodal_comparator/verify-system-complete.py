#!/usr/bin/env python3
"""
Comprehensive System Verification Script
Tests all components: Frontend → Backend → XAMPP DB → ML Service
"""

import requests
import json
import time
import os
import sys
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('verification.log'),
        logging.StreamHandler()
    ]
)

class SystemVerifier:
    def __init__(self):
        self.base_urls = {
            'backend': 'http://localhost:8000',
            'ml_service': 'http://localhost:9000',
            'frontend': 'http://localhost:3000',
            'prometheus': 'http://localhost:9090',
            'grafana': 'http://localhost:3001'
        }
        self.results = {
            'health_checks': {},
            'api_tests': {},
            'file_upload_tests': {},
            'ml_integration_tests': {},
            'database_tests': {},
            'overall_status': 'unknown'
        }
        self.auth_token = None

    def log_result(self, test_name, success, message, details=None):
        """Log test result"""
        status = "PASS" if success else "FAIL"
        logging.info(f"{status} - {test_name}: {message}")
        
        if details:
            logging.debug(f"Details: {details}")
        
        return success

    def check_service_health(self, service_name, url, endpoint='/health'):
        """Check if a service is healthy"""
        try:
            response = requests.get(f"{url}{endpoint}", timeout=10)
            success = response.status_code == 200
            
            self.results['health_checks'][service_name] = {
                'status': 'healthy' if success else 'unhealthy',
                'response_code': response.status_code,
                'response_time': response.elapsed.total_seconds()
            }
            
            return self.log_result(
                f"{service_name} Health Check",
                success,
                f"Response: {response.status_code} in {response.elapsed.total_seconds():.2f}s"
            )
        except Exception as e:
            self.results['health_checks'][service_name] = {
                'status': 'unreachable',
                'error': str(e)
            }
            return self.log_result(f"{service_name} Health Check", False, f"Error: {str(e)}")

    def test_authentication(self):
        """Test user authentication flow"""
        try:
            # Test registration
            register_data = {
                'name': 'Test User',
                'email': 'test@example.com',
                'password': 'password123',
                'password_confirmation': 'password123',
                'role': 'lab_tech'
            }
            
            response = requests.post(
                f"{self.base_urls['backend']}/api/register",
                json=register_data,
                timeout=10
            )
            
            if response.status_code == 201:
                data = response.json()
                self.auth_token = data.get('token')
                
                # Test login
                login_data = {
                    'email': 'test@example.com',
                    'password': 'password123'
                }
                
                login_response = requests.post(
                    f"{self.base_urls['backend']}/api/login",
                    json=login_data,
                    timeout=10
                )
                
                if login_response.status_code == 200:
                    return self.log_result(
                        "Authentication Test",
                        True,
                        "Registration and login successful"
                    )
                else:
                    return self.log_result(
                        "Authentication Test",
                        False,
                        f"Login failed: {login_response.status_code}"
                    )
            else:
                return self.log_result(
                    "Authentication Test",
                    False,
                    f"Registration failed: {response.status_code}"
                )
                
        except Exception as e:
            return self.log_result("Authentication Test", False, f"Error: {str(e)}")

    def test_file_upload(self):
        """Test file upload and ML processing"""
        if not self.auth_token:
            return self.log_result("File Upload Test", False, "No auth token available")
        
        try:
            # Create a test patient first
            patient_data = {
                'name': 'Test Patient',
                'email': 'patient@example.com',
                'age': 30,
                'gender': 'male'
            }
            
            headers = {'Authorization': f'Bearer {self.auth_token}'}
            patient_response = requests.post(
                f"{self.base_urls['backend']}/api/patients",
                json=patient_data,
                headers=headers,
                timeout=10
            )
            
            if patient_response.status_code != 201:
                return self.log_result("File Upload Test", False, "Failed to create test patient")
            
            patient_id = patient_response.json()['data']['id']
            
            # Create a test file
            test_file_content = b"Test medical data for ML processing"
            test_file = ('test_sample.txt', test_file_content, 'text/plain')
            
            # Test file upload
            upload_data = {
                'patient_id': patient_id,
                'sample_type': 'blood_test',
                'description': 'Test sample for verification'
            }
            
            files = {'files': [test_file]}
            
            upload_response = requests.post(
                f"{self.base_urls['backend']}/api/samples/upload",
                data=upload_data,
                files=files,
                headers=headers,
                timeout=30
            )
            
            if upload_response.status_code == 201:
                upload_result = upload_response.json()
                sample_id = upload_result['samples'][0]['id']
                
                # Wait for ML processing
                time.sleep(10)
                
                # Check sample status
                sample_response = requests.get(
                    f"{self.base_urls['backend']}/api/samples/{sample_id}",
                    headers=headers,
                    timeout=10
                )
                
                if sample_response.status_code == 200:
                    sample_data = sample_response.json()['data']
                    status = sample_data.get('status', 'unknown')
                    
                    return self.log_result(
                        "File Upload Test",
                        True,
                        f"File uploaded successfully, status: {status}",
                        sample_data
                    )
                else:
                    return self.log_result(
                        "File Upload Test",
                        False,
                        f"Failed to retrieve sample: {sample_response.status_code}"
                    )
            else:
                return self.log_result(
                    "File Upload Test",
                    False,
                    f"Upload failed: {upload_response.status_code} - {upload_response.text}"
                )
                
        except Exception as e:
            return self.log_result("File Upload Test", False, f"Error: {str(e)}")

    def test_database_connection(self):
        """Test database connectivity and migrations"""
        try:
            # Test database health through backend
            response = requests.get(f"{self.base_urls['backend']}/api/health", timeout=10)
            
            if response.status_code == 200:
                health_data = response.json()
                db_status = health_data.get('checks', {}).get('database', {})
                
                if db_status.get('status') == 'healthy':
                    return self.log_result(
                        "Database Test",
                        True,
                        "Database connection healthy",
                        db_status
                    )
                else:
                    return self.log_result(
                        "Database Test",
                        False,
                        f"Database unhealthy: {db_status.get('message', 'Unknown error')}"
                    )
            else:
                return self.log_result(
                    "Database Test",
                    False,
                    f"Health check failed: {response.status_code}"
                )
                
        except Exception as e:
            return self.log_result("Database Test", False, f"Error: {str(e)}")

    def test_ml_service_integration(self):
        """Test ML service integration"""
        try:
            # Test ML service health
            response = requests.get(f"{self.base_urls['ml_service']}/health", timeout=10)
            
            if response.status_code == 200:
                ml_data = response.json()
                
                # Test model status
                model_response = requests.get(
                    f"{self.base_urls['ml_service']}/api/model/status",
                    timeout=10
                )
                
                if model_response.status_code == 200:
                    return self.log_result(
                        "ML Service Integration Test",
                        True,
                        "ML service and model are healthy",
                        ml_data
                    )
                else:
                    return self.log_result(
                        "ML Service Integration Test",
                        False,
                        f"Model status check failed: {model_response.status_code}"
                    )
            else:
                return self.log_result(
                    "ML Service Integration Test",
                    False,
                    f"ML service health check failed: {response.status_code}"
                )
                
        except Exception as e:
            return self.log_result("ML Service Integration Test", False, f"Error: {str(e)}")

    def test_api_endpoints(self):
        """Test various API endpoints"""
        if not self.auth_token:
            return self.log_result("API Endpoints Test", False, "No auth token available")
        
        endpoints = [
            ('/api/me', 'GET', 'User profile'),
            ('/api/samples', 'GET', 'Samples list'),
            ('/api/patients', 'GET', 'Patients list'),
            ('/api/analyses', 'GET', 'Analyses list'),
        ]
        
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        passed = 0
        total = len(endpoints)
        
        for endpoint, method, description in endpoints:
            try:
                if method == 'GET':
                    response = requests.get(
                        f"{self.base_urls['backend']}{endpoint}",
                        headers=headers,
                        timeout=10
                    )
                
                if response.status_code in [200, 201]:
                    passed += 1
                    self.log_result(f"API Test - {description}", True, f"Status: {response.status_code}")
                else:
                    self.log_result(f"API Test - {description}", False, f"Status: {response.status_code}")
                    
            except Exception as e:
                self.log_result(f"API Test - {description}", False, f"Error: {str(e)}")
        
        success = passed == total
        return self.log_result(
            "API Endpoints Test",
            success,
            f"Passed {passed}/{total} endpoint tests"
        )

    def test_monitoring(self):
        """Test monitoring and metrics"""
        try:
            # Test Prometheus
            prometheus_response = requests.get(f"{self.base_urls['prometheus']}/api/v1/query?query=up", timeout=10)
            prometheus_ok = prometheus_response.status_code == 200
            
            # Test Grafana
            grafana_response = requests.get(f"{self.base_urls['grafana']}/api/health", timeout=10)
            grafana_ok = grafana_response.status_code == 200
            
            success = prometheus_ok and grafana_ok
            
            return self.log_result(
                "Monitoring Test",
                success,
                f"Prometheus: {'OK' if prometheus_ok else 'FAIL'}, Grafana: {'OK' if grafana_ok else 'FAIL'}"
            )
            
        except Exception as e:
            return self.log_result("Monitoring Test", False, f"Error: {str(e)}")

    def run_comprehensive_verification(self):
        """Run all verification tests"""
        logging.info("Starting comprehensive system verification...")
        logging.info("=" * 60)
        
        # Health checks
        logging.info("1. HEALTH CHECKS")
        logging.info("-" * 20)
        self.check_service_health('Backend', self.base_urls['backend'])
        self.check_service_health('ML Service', self.base_urls['ml_service'])
        self.check_service_health('Frontend', self.base_urls['frontend'])
        self.check_service_health('Prometheus', self.base_urls['prometheus'])
        self.check_service_health('Grafana', self.base_urls['grafana'])
        
        # Database tests
        logging.info("\n2. DATABASE TESTS")
        logging.info("-" * 20)
        self.test_database_connection()
        
        # Authentication tests
        logging.info("\n3. AUTHENTICATION TESTS")
        logging.info("-" * 20)
        self.test_authentication()
        
        # API tests
        logging.info("\n4. API TESTS")
        logging.info("-" * 20)
        self.test_api_endpoints()
        
        # File upload tests
        logging.info("\n5. FILE UPLOAD TESTS")
        logging.info("-" * 20)
        self.test_file_upload()
        
        # ML integration tests
        logging.info("\n6. ML INTEGRATION TESTS")
        logging.info("-" * 20)
        self.test_ml_service_integration()
        
        # Monitoring tests
        logging.info("\n7. MONITORING TESTS")
        logging.info("-" * 20)
        self.test_monitoring()
        
        # Generate summary
        self.generate_summary()

    def generate_summary(self):
        """Generate verification summary"""
        logging.info("\n" + "=" * 60)
        logging.info("VERIFICATION SUMMARY")
        logging.info("=" * 60)
        
        # Count results
        total_tests = 0
        passed_tests = 0
        
        for category, tests in self.results.items():
            if category == 'overall_status':
                continue
            for test_name, result in tests.items():
                total_tests += 1
                if isinstance(result, dict) and result.get('status') in ['healthy', 'PASS']:
                    passed_tests += 1
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        logging.info(f"Total Tests: {total_tests}")
        logging.info(f"Passed: {passed_tests}")
        logging.info(f"Failed: {total_tests - passed_tests}")
        logging.info(f"Success Rate: {success_rate:.1f}%")
        
        # Overall status
        if success_rate >= 90:
            overall_status = "EXCELLENT"
        elif success_rate >= 80:
            overall_status = "GOOD"
        elif success_rate >= 70:
            overall_status = "FAIR"
        else:
            overall_status = "POOR"
        
        logging.info(f"Overall Status: {overall_status}")
        
        # Save detailed results
        with open('verification_results.json', 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        logging.info(f"\nDetailed results saved to: verification_results.json")
        logging.info(f"Verification log saved to: verification.log")

if __name__ == "__main__":
    verifier = SystemVerifier()
    verifier.run_comprehensive_verification()
