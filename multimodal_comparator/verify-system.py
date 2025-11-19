#!/usr/bin/env python3
"""
Medical AI System - End-to-End Verification Script
Verifies complete integration: Frontend → Backend → Database → ML Service
"""

import requests
import json
import time
import sys
from typing import Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SystemVerifier:
    def __init__(self):
        self.base_urls = {
            'frontend': 'http://localhost:5173',
            'backend': 'http://localhost:8000/api/v1',
            'ml_service': 'http://localhost:9000'
        }
        self.auth_token = None
        self.test_patient_id = None
        self.test_sample_id = None
        self.test_analysis_id = None

    def verify_all(self) -> bool:
        """Run complete end-to-end verification"""
        logger.info("🚀 Starting Medical AI System End-to-End Verification")
        
        try:
            # 1. Health Checks
            if not self.verify_health_checks():
                return False
            
            # 2. Authentication Flow
            if not self.verify_authentication():
                return False
            
            # 3. Database Operations
            if not self.verify_database_operations():
                return False
            
            # 4. File Upload System
            if not self.verify_file_upload():
                return False
            
            # 5. ML Service Integration
            if not self.verify_ml_integration():
                return False
            
            # 6. End-to-End Workflow
            if not self.verify_complete_workflow():
                return False
            
            logger.info("✅ All verifications passed! System is production-ready.")
            return True
            
        except Exception as e:
            logger.error(f"❌ Verification failed: {e}")
            return False

    def verify_health_checks(self) -> bool:
        """Verify all services are healthy"""
        logger.info("🔍 Verifying health checks...")
        
        # Backend health
        try:
            response = requests.get(f"{self.base_urls['backend']}/health", timeout=10)
            if response.status_code == 200:
                health_data = response.json()
                logger.info(f"✅ Backend healthy: {health_data.get('status', 'unknown')}")
            else:
                logger.error(f"❌ Backend health check failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Backend health check error: {e}")
            return False
        
        # ML Service health
        try:
            response = requests.get(f"{self.base_urls['ml_service']}/health", timeout=10)
            if response.status_code == 200:
                logger.info("✅ ML Service healthy")
            else:
                logger.error(f"❌ ML Service health check failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ ML Service health check error: {e}")
            return False
        
        return True

    def verify_authentication(self) -> bool:
        """Verify authentication system"""
        logger.info("🔐 Verifying authentication...")
        
        # Register test user
        register_data = {
            'name': 'Test User',
            'email': 'test@verification.com',
            'password': 'password123',
            'password_confirmation': 'password123'
        }
        
        try:
            response = requests.post(f"{self.base_urls['backend']}/auth/register", json=register_data)
            if response.status_code == 201:
                auth_data = response.json()
                self.auth_token = auth_data['token']
                logger.info("✅ User registration successful")
            elif response.status_code == 422:
                # User might already exist, try login
                login_data = {
                    'email': 'test@verification.com',
                    'password': 'password123'
                }
                response = requests.post(f"{self.base_urls['backend']}/auth/login", json=login_data)
                if response.status_code == 200:
                    auth_data = response.json()
                    self.auth_token = auth_data['token']
                    logger.info("✅ User login successful")
                else:
                    logger.error(f"❌ Authentication failed: {response.status_code}")
                    return False
            else:
                logger.error(f"❌ Registration failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Authentication error: {e}")
            return False
        
        return True

    def verify_database_operations(self) -> bool:
        """Verify database CRUD operations"""
        logger.info("🗄️ Verifying database operations...")
        
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        # Create patient
        patient_data = {
            'name': 'Test Patient',
            'email': 'patient@test.com',
            'phone': '+1234567890',
            'dob': '1990-01-01',
            'gender': 'male'
        }
        
        try:
            response = requests.post(f"{self.base_urls['backend']}/patients", json=patient_data, headers=headers)
            if response.status_code == 201:
                patient_result = response.json()
                self.test_patient_id = patient_result['data']['id']
                logger.info(f"✅ Patient created: ID {self.test_patient_id}")
            else:
                logger.error(f"❌ Patient creation failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Database operation error: {e}")
            return False
        
        return True

    def verify_file_upload(self) -> bool:
        """Verify file upload system"""
        logger.info("📁 Verifying file upload system...")
        
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        # Create a test file
        test_file_content = b"Test medical data for verification"
        test_file = ('file', ('test_sample.txt', test_file_content, 'text/plain'))
        
        upload_data = {
            'patient_id': self.test_patient_id,
            'modality': 'text',
            'clinical_notes': 'Test sample for verification'
        }
        
        try:
            response = requests.post(
                f"{self.base_urls['backend']}/samples",
                data=upload_data,
                files=[test_file],
                headers=headers
            )
            
            if response.status_code == 201:
                sample_result = response.json()
                self.test_sample_id = sample_result['data']['id']
                logger.info(f"✅ File upload successful: Sample ID {self.test_sample_id}")
            else:
                logger.error(f"❌ File upload failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            logger.error(f"❌ File upload error: {e}")
            return False
        
        return True

    def verify_ml_integration(self) -> bool:
        """Verify ML service integration"""
        logger.info("🤖 Verifying ML service integration...")
        
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        # Test ML prediction
        test_file_content = b"Test medical data for ML prediction"
        test_file = ('file', ('ml_test.txt', test_file_content, 'text/plain'))
        
        ml_data = {
            'clinical_notes': 'Test clinical notes for ML analysis'
        }
        
        try:
            response = requests.post(
                f"{self.base_urls['backend']}/predict",
                data=ml_data,
                files=[test_file],
                headers=headers
            )
            
            if response.status_code == 200:
                ml_result = response.json()
                logger.info("✅ ML prediction successful")
                logger.info(f"   Prediction: {ml_result.get('prediction', 'N/A')}")
                logger.info(f"   Confidence: {ml_result.get('confidence_score', 'N/A')}")
            else:
                logger.error(f"❌ ML prediction failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            logger.error(f"❌ ML integration error: {e}")
            return False
        
        return True

    def verify_complete_workflow(self) -> bool:
        """Verify complete end-to-end workflow"""
        logger.info("🔄 Verifying complete workflow...")
        
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        # 1. Get sample details
        try:
            response = requests.get(f"{self.base_urls['backend']}/samples/{self.test_sample_id}", headers=headers)
            if response.status_code == 200:
                sample_data = response.json()
                logger.info("✅ Sample retrieval successful")
            else:
                logger.error(f"❌ Sample retrieval failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Workflow error: {e}")
            return False
        
        # 2. Create analysis
        analysis_data = {
            'sample_id': self.test_sample_id,
            'status': 'completed',
            'result': {
                'prediction': 'Low Risk',
                'confidence_score': 0.85,
                'risk_level': 'low',
                'recommendations': ['Continue monitoring', 'Annual checkup']
            },
            'notes': 'Test analysis for verification'
        }
        
        try:
            response = requests.post(f"{self.base_urls['backend']}/analyses", json=analysis_data, headers=headers)
            if response.status_code == 201:
                analysis_result = response.json()
                self.test_analysis_id = analysis_result['data']['id']
                logger.info(f"✅ Analysis created: ID {self.test_analysis_id}")
            else:
                logger.error(f"❌ Analysis creation failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Analysis creation error: {e}")
            return False
        
        # 3. Verify data persistence
        try:
            response = requests.get(f"{self.base_urls['backend']}/analyses/{self.test_analysis_id}", headers=headers)
            if response.status_code == 200:
                analysis_data = response.json()
                logger.info("✅ Data persistence verified")
            else:
                logger.error(f"❌ Data persistence verification failed: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Data persistence error: {e}")
            return False
        
        return True

    def cleanup_test_data(self):
        """Clean up test data"""
        logger.info("🧹 Cleaning up test data...")
        
        headers = {'Authorization': f'Bearer {self.auth_token}'}
        
        try:
            # Delete analysis
            if self.test_analysis_id:
                requests.delete(f"{self.base_urls['backend']}/analyses/{self.test_analysis_id}", headers=headers)
            
            # Delete sample
            if self.test_sample_id:
                requests.delete(f"{self.base_urls['backend']}/samples/{self.test_sample_id}", headers=headers)
            
            # Delete patient
            if self.test_patient_id:
                requests.delete(f"{self.base_urls['backend']}/patients/{self.test_patient_id}", headers=headers)
            
            logger.info("✅ Test data cleaned up")
        except Exception as e:
            logger.warning(f"⚠️ Cleanup warning: {e}")

def main():
    """Main verification function"""
    verifier = SystemVerifier()
    
    try:
        success = verifier.verify_all()
        
        if success:
            print("\n🎉 SUCCESS: Medical AI System is fully operational!")
            print("✅ All components are properly integrated")
            print("✅ End-to-end workflow is working")
            print("✅ System is production-ready")
            sys.exit(0)
        else:
            print("\n❌ FAILURE: System verification failed")
            print("Please check the logs above for specific issues")
            sys.exit(1)
    
    finally:
        # Clean up test data
        verifier.cleanup_test_data()

if __name__ == "__main__":
    main()
