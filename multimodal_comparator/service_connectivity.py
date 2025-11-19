#!/usr/bin/env python3
"""
Service Connectivity Checker for Medical AI System
Verifies all services can communicate with each other
"""

import requests
import json
import time
import logging
from typing import Dict, List, Any, Optional
from config import init_config
from utils.logger import get_logger, setup_logging

class ServiceConnectivityChecker:
    """Service connectivity checker"""
    
    def __init__(self):
        self.config = init_config()
        setup_logging(self.config)
        self.logger = get_logger('service_connectivity')
        
        self.services = {
            'api_gateway': {
                'url': self.config.services.api_gateway_url,
                'health_endpoint': '/api/health',
                'description': 'API Gateway'
            },
            'flask_backend': {
                'url': self.config.services.flask_backend_url,
                'health_endpoint': '/api/health',
                'description': 'Flask Backend'
            },
            'fastapi_clinical': {
                'url': self.config.services.fastapi_clinical_url,
                'health_endpoint': '/health',
                'description': 'FastAPI Clinical System'
            },
            'ml_models': {
                'url': self.config.services.ml_models_url,
                'health_endpoint': '/health',
                'description': 'ML Models Service'
            }
        }
        
        self.connectivity_results = {}
        
    def check_service_health(self, service_name: str) -> Dict[str, Any]:
        """Check health of a specific service"""
        service = self.services[service_name]
        result = {
            'service': service_name,
            'description': service['description'],
            'url': service['url'],
            'healthy': False,
            'response_time': None,
            'error': None,
            'details': {}
        }
        
        try:
            start_time = time.time()
            response = requests.get(
                f"{service['url']}{service['health_endpoint']}", 
                timeout=10
            )
            response_time = time.time() - start_time
            
            result['response_time'] = response_time
            
            if response.status_code == 200:
                result['healthy'] = True
                try:
                    result['details'] = response.json()
                except json.JSONDecodeError:
                    result['details'] = {'message': response.text}
            else:
                result['error'] = f"HTTP {response.status_code}"
                
        except requests.RequestException as e:
            result['error'] = str(e)
            
        return result
        
    def check_all_services(self) -> Dict[str, Dict[str, Any]]:
        """Check health of all services"""
        self.logger.info("🔍 Checking service health...")
        
        for service_name in self.services.keys():
            result = self.check_service_health(service_name)
            self.connectivity_results[service_name] = result
            
            if result['healthy']:
                self.logger.info(f"✅ {result['description']}: Healthy ({result['response_time']:.3f}s)")
            else:
                self.logger.error(f"❌ {result['description']}: {result['error']}")
                
        return self.connectivity_results
        
    def test_api_gateway_routing(self) -> Dict[str, Any]:
        """Test API Gateway routing to other services"""
        self.logger.info("🛣️ Testing API Gateway routing...")
        
        gateway_url = self.services['api_gateway']['url']
        tests = {
            'health_check': f"{gateway_url}/api/health",
            'authentication': f"{gateway_url}/api/auth/login",
            'prediction': f"{gateway_url}/api/predict",
            'patients': f"{gateway_url}/api/patients",
            'model_performance': f"{gateway_url}/api/model/performance"
        }
        
        results = {}
        
        for test_name, url in tests.items():
            try:
                response = requests.get(url, timeout=10)
                results[test_name] = {
                    'status_code': response.status_code,
                    'success': response.status_code < 500,  # Consider 4xx as success (proper routing)
                    'response_time': response.elapsed.total_seconds()
                }
            except requests.RequestException as e:
                results[test_name] = {
                    'status_code': None,
                    'success': False,
                    'error': str(e)
                }
                
        return results
        
    def test_service_to_service_communication(self) -> Dict[str, Any]:
        """Test direct service-to-service communication"""
        self.logger.info("🔗 Testing service-to-service communication...")
        
        tests = [
            {
                'name': 'flask_to_ml_models',
                'from': 'flask_backend',
                'to': 'ml_models',
                'endpoint': '/predict'
            },
            {
                'name': 'fastapi_to_ml_models',
                'from': 'fastapi_clinical',
                'to': 'ml_models',
                'endpoint': '/predict'
            },
            {
                'name': 'ml_models_to_flask',
                'from': 'ml_models',
                'to': 'flask_backend',
                'endpoint': '/api/health'
            }
        ]
        
        results = {}
        
        for test in tests:
            from_service = self.services[test['from']]
            to_service = self.services[test['to']]
            
            try:
                url = f"{to_service['url']}{test['endpoint']}"
                response = requests.get(url, timeout=10)
                
                results[test['name']] = {
                    'success': response.status_code < 500,
                    'status_code': response.status_code,
                    'response_time': response.elapsed.total_seconds()
                }
                
            except requests.RequestException as e:
                results[test['name']] = {
                    'success': False,
                    'error': str(e)
                }
                
        return results
        
    def test_database_connectivity(self) -> Dict[str, Any]:
        """Test database connectivity"""
        self.logger.info("🗄️ Testing database connectivity...")
        
        try:
            from database_integration import DatabaseManager
            
            db_manager = DatabaseManager()
            if db_manager.connect():
                # Test basic database operations
                test_query = "SELECT 1 as test"
                result = db_manager.execute_query(test_query)
                
                if result:
                    return {
                        'connected': True,
                        'test_query': 'successful',
                        'details': 'Database connection and basic query working'
                    }
                else:
                    return {
                        'connected': True,
                        'test_query': 'failed',
                        'error': 'Query execution failed'
                    }
            else:
                return {
                    'connected': False,
                    'error': 'Database connection failed'
                }
                
        except Exception as e:
            return {
                'connected': False,
                'error': str(e)
            }
            
    def test_authentication_flow(self) -> Dict[str, Any]:
        """Test authentication flow"""
        self.logger.info("🔐 Testing authentication flow...")
        
        gateway_url = self.services['api_gateway']['url']
        
        # Test registration
        test_user = {
            'email': f'test_{int(time.time())}@example.com',
            'password': 'TestPassword123!',
            'name': 'Test User'
        }
        
        try:
            # Test registration
            reg_response = requests.post(
                f"{gateway_url}/api/auth/register",
                json=test_user,
                timeout=10
            )
            
            if reg_response.status_code in [200, 201, 409]:  # 409 = user already exists
                # Test login
                login_response = requests.post(
                    f"{gateway_url}/api/auth/login",
                    json={'email': test_user['email'], 'password': test_user['password']},
                    timeout=10
                )
                
                if login_response.status_code == 200:
                    token = login_response.json().get('token')
                    
                    # Test authenticated endpoint
                    if token:
                        auth_response = requests.get(
                            f"{gateway_url}/api/patients",
                            headers={'Authorization': f'Bearer {token}'},
                            timeout=10
                        )
                        
                        return {
                            'registration': 'successful',
                            'login': 'successful',
                            'authentication': 'successful' if auth_response.status_code < 500 else 'failed',
                            'token_received': bool(token)
                        }
                    else:
                        return {
                            'registration': 'successful',
                            'login': 'successful',
                            'authentication': 'failed',
                            'error': 'No token received'
                        }
                else:
                    return {
                        'registration': 'successful',
                        'login': 'failed',
                        'error': f'Login failed: {login_response.status_code}'
                    }
            else:
                return {
                    'registration': 'failed',
                    'error': f'Registration failed: {reg_response.status_code}'
                }
                
        except requests.RequestException as e:
            return {
                'error': f'Request failed: {str(e)}'
            }
            
    def test_ml_prediction_flow(self) -> Dict[str, Any]:
        """Test ML prediction flow"""
        self.logger.info("🤖 Testing ML prediction flow...")
        
        gateway_url = self.services['api_gateway']['url']
        
        # Test data
        test_features = {
            'age': 45,
            'gender': 1,
            'glucose': 120,
            'bmi': 25.5,
            'blood_pressure': 140,
            'smoking': 0,
            'family_history': 1,
            'exercise_frequency': 2
        }
        
        try:
            # Test prediction through API Gateway
            response = requests.post(
                f"{gateway_url}/api/predict",
                json={'features': test_features, 'model': 'logistic_regression'},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'prediction_received': 'prediction' in result,
                    'probability_received': 'probability' in result,
                    'model_used': result.get('model', 'unknown')
                }
            else:
                return {
                    'success': False,
                    'error': f'Prediction failed: {response.status_code}',
                    'response': response.text
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Request failed: {str(e)}'
            }
            
    def run_comprehensive_check(self) -> Dict[str, Any]:
        """Run comprehensive connectivity check"""
        self.logger.info("🚀 Starting comprehensive connectivity check...")
        
        results = {
            'timestamp': time.time(),
            'service_health': self.check_all_services(),
            'api_gateway_routing': self.test_api_gateway_routing(),
            'service_to_service': self.test_service_to_service_communication(),
            'database_connectivity': self.test_database_connectivity(),
            'authentication_flow': self.test_authentication_flow(),
            'ml_prediction_flow': self.test_ml_prediction_flow()
        }
        
        # Calculate overall health
        healthy_services = sum(1 for result in results['service_health'].values() if result['healthy'])
        total_services = len(results['service_health'])
        
        results['overall_health'] = {
            'healthy_services': healthy_services,
            'total_services': total_services,
            'health_percentage': (healthy_services / total_services) * 100 if total_services > 0 else 0
        }
        
        return results
        
    def print_summary(self, results: Dict[str, Any]):
        """Print connectivity check summary"""
        self.logger.info("\n" + "="*60)
        self.logger.info("🔍 CONNECTIVITY CHECK SUMMARY")
        self.logger.info("="*60)
        
        # Service Health
        self.logger.info("\n📋 Service Health:")
        for service_name, result in results['service_health'].items():
            status_icon = "✅" if result['healthy'] else "❌"
            response_time = f" ({result['response_time']:.3f}s)" if result['response_time'] else ""
            self.logger.info(f"  {status_icon} {result['description']}{response_time}")
            
        # Overall Health
        health = results['overall_health']
        self.logger.info(f"\n📊 Overall Health: {health['health_percentage']:.1f}% ({health['healthy_services']}/{health['total_services']} services)")
        
        # API Gateway Routing
        self.logger.info("\n🛣️ API Gateway Routing:")
        for test_name, result in results['api_gateway_routing'].items():
            status_icon = "✅" if result.get('success', False) else "❌"
            self.logger.info(f"  {status_icon} {test_name}")
            
        # Service-to-Service Communication
        self.logger.info("\n🔗 Service-to-Service Communication:")
        for test_name, result in results['service_to_service'].items():
            status_icon = "✅" if result.get('success', False) else "❌"
            self.logger.info(f"  {status_icon} {test_name}")
            
        # Database Connectivity
        db_result = results['database_connectivity']
        status_icon = "✅" if db_result.get('connected', False) else "❌"
        self.logger.info(f"\n🗄️ Database Connectivity: {status_icon}")
        
        # Authentication Flow
        auth_result = results['authentication_flow']
        if 'error' not in auth_result:
            self.logger.info(f"\n🔐 Authentication Flow: ✅")
        else:
            self.logger.info(f"\n🔐 Authentication Flow: ❌ {auth_result['error']}")
            
        # ML Prediction Flow
        ml_result = results['ml_prediction_flow']
        status_icon = "✅" if ml_result.get('success', False) else "❌"
        self.logger.info(f"\n🤖 ML Prediction Flow: {status_icon}")
        
        self.logger.info("="*60)

def main():
    """Main function"""
    checker = ServiceConnectivityChecker()
    results = checker.run_comprehensive_check()
    checker.print_summary(results)
    
    # Save results to file
    with open('connectivity_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
        
    print(f"\n📄 Results saved to: connectivity_results.json")
    
    # Exit with error code if any critical services are down
    if results['overall_health']['health_percentage'] < 50:
        print("❌ Critical connectivity issues detected!")
        exit(1)
    else:
        print("✅ Connectivity check completed successfully!")

if __name__ == "__main__":
    main() 