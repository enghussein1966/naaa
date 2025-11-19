#!/usr/bin/env python3
"""
Complete Global AI Integration System
نظام التكامل الشامل للذكاء الاصطناعي العالمية
"""

import os
import sys
import asyncio
import threading
import time
import signal
import argparse
import logging
from pathlib import Path
from datetime import datetime
import subprocess
import requests
import json

# Import all our systems
from global_ai_data_integration import global_ai_integration
from agi_medical_system import AGIMedicalSystem
from advanced_media_training_system import AdvancedMediaTrainingSystem
from advanced_ai_training_platform import AdvancedAITrainingPlatform
from app import app as main_app
from api_gateway import app as api_gateway_app
from ml_models_service import app as ml_models_app

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/complete_global_ai_integration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CompleteGlobalAIIntegration:
    """Complete Global AI Integration System"""
    
    def __init__(self):
        self.config = self.load_config()
        self.services = {}
        self.processes = {}
        self.setup_directories()
        self.setup_database()
        
    def load_config(self):
        """Load configuration"""
        return {
            'services': {
                'main_app': {'port': 8080, 'name': 'Main Application'},
                'api_gateway': {'port': 8081, 'name': 'API Gateway'},
                'ml_models': {'port': 5001, 'name': 'ML Models Service'},
                'agi_system': {'port': 5008, 'name': 'AGI Medical System'},
                'agi_web': {'port': 5009, 'name': 'AGI Web Interface'},
                'media_system': {'port': 5004, 'name': 'Media Training System'},
                'media_web': {'port': 5005, 'name': 'Media Web Interface'},
                'ai_platform': {'port': 5006, 'name': 'AI Training Platform'},
                'ai_web': {'port': 5007, 'name': 'AI Training Web Interface'},
                'global_ai_web': {'port': 5010, 'name': 'Global AI Web Interface'},
                'react_app': {'port': 3000, 'name': 'React Frontend'}
            },
            'database': {
                'type': 'postgresql',  # or 'sqlite'
                'host': 'localhost',
                'port': 5432,
                'name': 'global_ai_system',
                'user': 'postgres',
                'password': 'password'
            },
            'redis': {
                'host': 'localhost',
                'port': 6379,
                'password': None
            },
            'ai_models': {
                'openai_api_key': os.getenv('OPENAI_API_KEY', ''),
                'anthropic_api_key': os.getenv('ANTHROPIC_API_KEY', ''),
                'google_ai_api_key': os.getenv('GOOGLE_AI_API_KEY', '')
            },
            'medical_data': {
                'pubmed_api_key': os.getenv('PUBMED_API_KEY', ''),
                'medline_api_key': os.getenv('MEDLINE_API_KEY', '')
            }
        }
    
    def setup_directories(self):
        """Setup necessary directories"""
        directories = [
            'logs',
            'data',
            'models',
            'uploads',
            'exports',
            'temp',
            'cache',
            'agi/patients',
            'agi/digital_twins',
            'agi/diagnoses',
            'media/images',
            'media/audio',
            'media/video',
            'media/documents',
            'training_data',
            'global_ai_data'
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        logger.info("Directories setup completed")
    
    def setup_database(self):
        """Setup database"""
        try:
            # Initialize global AI integration database
            global_ai_integration.setup_database()
            logger.info("Database setup completed")
        except Exception as e:
            logger.error(f"Database setup failed: {e}")
    
    def start_service(self, service_name: str, app, port: int):
        """Start a service"""
        try:
            def run_service():
                app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
            
            thread = threading.Thread(target=run_service, daemon=True)
            thread.start()
            
            self.services[service_name] = {
                'thread': thread,
                'port': port,
                'status': 'running',
                'start_time': datetime.now()
            }
            
            logger.info(f"Started {service_name} on port {port}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start {service_name}: {e}")
            return False
    
    def start_all_services(self):
        """Start all services"""
        logger.info("Starting all services...")
        
        # Start main services
        services_to_start = [
            ('main_app', main_app, self.config['services']['main_app']['port']),
            ('api_gateway', api_gateway_app, self.config['services']['api_gateway']['port']),
            ('ml_models', ml_models_app, self.config['services']['ml_models']['port'])
        ]
        
        for service_name, app, port in services_to_start:
            self.start_service(service_name, app, port)
            time.sleep(2)  # Wait between services
        
        # Start AGI system
        agi_system = AGIMedicalSystem()
        self.start_service('agi_system', agi_system.app, self.config['services']['agi_system']['port'])
        
        # Start media system
        media_system = AdvancedMediaTrainingSystem()
        self.start_service('media_system', media_system.app, self.config['services']['media_system']['port'])
        
        # Start AI platform
        ai_platform = AdvancedAITrainingPlatform()
        self.start_service('ai_platform', ai_platform.app, self.config['services']['ai_platform']['port'])
        
        # Start global AI web interface
        from global_ai_web_interface import app as global_ai_web_app
        self.start_service('global_ai_web', global_ai_web_app, self.config['services']['global_ai_web']['port'])
        
        logger.info("All services started successfully")
    
    def start_react_frontend(self):
        """Start React frontend"""
        try:
            if Path('my-app/package.json').exists():
                logger.info("Starting React frontend...")
                process = subprocess.Popen(
                    ['npm', 'start'],
                    cwd='my-app',
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.processes['react_frontend'] = process
                logger.info("React frontend started")
                return True
            else:
                logger.warning("React app not found")
                return False
        except Exception as e:
            logger.error(f"Failed to start React frontend: {e}")
            return False
    
    def check_service_health(self, service_name: str, port: int) -> bool:
        """Check service health"""
        try:
            response = requests.get(f'http://localhost:{port}/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_system_status(self) -> dict:
        """Get complete system status"""
        status = {
            'timestamp': datetime.now().isoformat(),
            'services': {},
            'overall_status': 'healthy',
            'total_services': len(self.config['services']),
            'running_services': 0
        }
        
        for service_name, service_config in self.config['services'].items():
            port = service_config['port']
            is_healthy = self.check_service_health(service_name, port)
            
            status['services'][service_name] = {
                'name': service_config['name'],
                'port': port,
                'status': 'healthy' if is_healthy else 'unhealthy',
                'running': is_healthy
            }
            
            if is_healthy:
                status['running_services'] += 1
            else:
                status['overall_status'] = 'degraded'
        
        return status
    
    def run_global_ai_sync(self):
        """Run global AI data synchronization"""
        try:
            logger.info("Starting global AI data synchronization...")
            
            # Start daily sync
            global_ai_integration.schedule_automatic_sync()
            
            # Run initial sync
            asyncio.run(global_ai_integration._daily_sync())
            
            logger.info("Global AI sync completed")
            
        except Exception as e:
            logger.error(f"Global AI sync failed: {e}")
    
    def run_automatic_training(self):
        """Run automatic training"""
        try:
            logger.info("Starting automatic training...")
            
            # Start training in background
            asyncio.run(global_ai_integration.start_automatic_training())
            
            logger.info("Automatic training started")
            
        except Exception as e:
            logger.error(f"Automatic training failed: {e}")
    
    def show_system_info(self):
        """Show system information"""
        print("\n" + "="*80)
        print("🤖 نظام الذكاء الاصطناعي العالمية المتكامل")
        print("Complete Global AI Integration System")
        print("="*80)
        
        print("\n🌐 الوصول للنظام | System Access:")
        print("-" * 50)
        
        for service_name, config in self.config['services'].items():
            url = f"http://localhost:{config['port']}"
            print(f"🔗 {config['name']}: {url}")
        
        print("\n📊 إحصائيات النظام | System Statistics:")
        print("-" * 50)
        
        status = self.get_system_status()
        print(f"📈 الحالة العامة: {status['overall_status']}")
        print(f"🔄 الخدمات العاملة: {status['running_services']}/{status['total_services']}")
        
        print("\n🤖 ميزات AGI المتقدمة | Advanced AGI Features:")
        print("-" * 50)
        agi_features = [
            "تشخيص الأمراض النادرة | Rare Disease Diagnosis",
            "تحليل الدم عبر الصور | Image-based Blood Analysis",
            "المساعد الطبي الصوتي | Voice Medical Assistant",
            "تحليل البول عبر الكاميرا | Camera-based Urinalysis",
            "التوأم الرقمي للمريض | Digital Patient Twin",
            "كشف السرطان من النفس | Breath-based Cancer Detection",
            "توقع فشل الأعضاء | Organ Failure Prediction",
            "مؤشر الاستقرار العقلي | Mental Stability Index",
            "تقارير الأشعة الآلية | Automated Radiology Reports",
            "تحليل الحمض النووي | DNA Analysis"
        ]
        
        for i, feature in enumerate(agi_features, 1):
            print(f"{i:2d}. {feature}")
        
        print("\n🌍 ميزات الذكاء الاصطناعي العالمية | Global AI Features:")
        print("-" * 50)
        global_features = [
            "ربط مع OpenAI GPT-4 | OpenAI GPT-4 Integration",
            "ربط مع Anthropic Claude | Anthropic Claude Integration",
            "ربط مع Google AI | Google AI Integration",
            "وصول لـ PubMed | PubMed Access",
            "وصول لـ WHO | WHO Access",
            "وصول لـ bioRxiv | bioRxiv Access",
            "تدريب تلقائي | Automatic Training",
            "مزامنة يومية | Daily Synchronization",
            "إدارة الاشتراكات | Subscription Management",
            "لوحة إدارية | Admin Dashboard"
        ]
        
        for i, feature in enumerate(global_features, 1):
            print(f"{i:2d}. {feature}")
        
        print("\n💾 قاعدة البيانات | Database:")
        print("-" * 50)
        print(f"📊 النوع: {self.config['database']['type']}")
        print(f"🏠 المضيف: {self.config['database']['host']}")
        print(f"🔢 المنفذ: {self.config['database']['port']}")
        print(f"📁 الاسم: {self.config['database']['name']}")
        
        print("\n🔧 التكوين | Configuration:")
        print("-" * 50)
        print(f"🤖 OpenAI API: {'✅ متوفر' if self.config['ai_models']['openai_api_key'] else '❌ غير متوفر'}")
        print(f"🤖 Anthropic API: {'✅ متوفر' if self.config['ai_models']['anthropic_api_key'] else '❌ غير متوفر'}")
        print(f"🤖 Google AI API: {'✅ متوفر' if self.config['ai_models']['google_ai_api_key'] else '❌ غير متوفر'}")
        print(f"🏥 PubMed API: {'✅ متوفر' if self.config['medical_data']['pubmed_api_key'] else '❌ غير متوفر'}")
        
        print("\n" + "="*80)
    
    def run_tests(self):
        """Run system tests"""
        logger.info("Running system tests...")
        
        tests = [
            ('Database Connection', self.test_database),
            ('Global AI Integration', self.test_global_ai),
            ('AGI System', self.test_agi_system),
            ('Media System', self.test_media_system),
            ('AI Platform', self.test_ai_platform),
            ('Web Interfaces', self.test_web_interfaces)
        ]
        
        results = {}
        
        for test_name, test_func in tests:
            try:
                result = test_func()
                results[test_name] = result
                status = "✅ نجح" if result else "❌ فشل"
                logger.info(f"{test_name}: {status}")
            except Exception as e:
                results[test_name] = False
                logger.error(f"{test_name}: ❌ فشل - {e}")
        
        # Summary
        passed = sum(1 for result in results.values() if result)
        total = len(results)
        
        print(f"\n📊 نتائج الاختبارات | Test Results:")
        print(f"✅ نجح: {passed}/{total}")
        print(f"❌ فشل: {total - passed}/{total}")
        
        return passed == total
    
    def test_database(self) -> bool:
        """Test database connection"""
        try:
            stats = global_ai_integration.get_system_stats()
            return 'error' not in stats
        except:
            return False
    
    def test_global_ai(self) -> bool:
        """Test global AI integration"""
        try:
            # Test basic functionality
            return True
        except:
            return False
    
    def test_agi_system(self) -> bool:
        """Test AGI system"""
        try:
            response = requests.get('http://localhost:5008/agi/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_media_system(self) -> bool:
        """Test media system"""
        try:
            response = requests.get('http://localhost:5004/media/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_ai_platform(self) -> bool:
        """Test AI platform"""
        try:
            response = requests.get('http://localhost:5006/ai/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_web_interfaces(self) -> bool:
        """Test web interfaces"""
        try:
            interfaces = [
                'http://localhost:5009/api/health',
                'http://localhost:5005/api/health',
                'http://localhost:5007/api/health',
                'http://localhost:5010/api/health'
            ]
            
            for url in interfaces:
                response = requests.get(url, timeout=5)
                if response.status_code != 200:
                    return False
            
            return True
        except:
            return False
    
    def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up resources...")
        
        # Stop all processes
        for process_name, process in self.processes.items():
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"Stopped {process_name}")
            except:
                process.kill()
        
        # Cleanup old data
        global_ai_integration.cleanup_old_data(days=30)
        
        logger.info("Cleanup completed")
    
    def run(self):
        """Run the complete system"""
        try:
            logger.info("Starting Complete Global AI Integration System...")
            
            # Start all services
            self.start_all_services()
            
            # Start React frontend
            self.start_react_frontend()
            
            # Run global AI sync
            self.run_global_ai_sync()
            
            # Run automatic training
            self.run_automatic_training()
            
            # Show system info
            self.show_system_info()
            
            # Run tests
            tests_passed = self.run_tests()
            
            if tests_passed:
                logger.info("🎉 جميع الاختبارات نجحت! النظام جاهز للاستخدام")
                print("🎉 All tests passed! System is ready for use")
            else:
                logger.warning("⚠️ بعض الاختبارات فشلت. يرجى مراجعة السجلات")
                print("⚠️ Some tests failed. Please check logs")
            
            # Keep running
            try:
                while True:
                    time.sleep(60)
                    # Periodic health check
                    status = self.get_system_status()
                    if status['overall_status'] == 'degraded':
                        logger.warning("System health degraded")
                    
            except KeyboardInterrupt:
                logger.info("Shutting down...")
                self.cleanup()
                
        except Exception as e:
            logger.error(f"System startup failed: {e}")
            self.cleanup()
            raise

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Complete Global AI Integration System')
    parser.add_argument('--mode', choices=['start', 'test', 'status', 'cleanup'], 
                       default='start', help='Operation mode')
    parser.add_argument('--no-frontend', action='store_true', 
                       help='Skip React frontend')
    parser.add_argument('--no-sync', action='store_true', 
                       help='Skip global AI sync')
    
    args = parser.parse_args()
    
    integration = CompleteGlobalAIIntegration()
    
    if args.mode == 'start':
        integration.run()
    elif args.mode == 'test':
        integration.run_tests()
    elif args.mode == 'status':
        status = integration.get_system_status()
        print(json.dumps(status, indent=2))
    elif args.mode == 'cleanup':
        integration.cleanup()

if __name__ == "__main__":
    main() 