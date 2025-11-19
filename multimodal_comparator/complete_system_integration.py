#!/usr/bin/env python3
"""
Complete System Integration
التكامل الشامل للنظام
Integrates: Media System, AI Training Platform, Main Medical AI System
"""

import os
import sys
import json
import logging
import asyncio
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

# Import all system components
from advanced_media_training_system import get_media_system, init_media_system
from advanced_ai_training_platform import get_ai_platform, init_ai_platform
from advanced_system_integration import AdvancedSystemIntegration
from advanced_database_integration import get_advanced_database
from advanced_ai_models_service import get_advanced_ai_service
from advanced_integration_config import get_advanced_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/complete_system_integration.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class CompleteSystemIntegration:
    """Complete System Integration Manager"""
    
    def __init__(self):
        self.config = get_advanced_config()
        self.db = get_advanced_database()
        self.ai_service = get_advanced_ai_service()
        self.media_system = get_media_system()
        self.ai_platform = get_ai_platform()
        self.main_integration = AdvancedSystemIntegration()
        
        # System status
        self.system_status = {
            'media_system': False,
            'ai_platform': False,
            'main_system': False,
            'database': False,
            'web_interfaces': False
        }
        
        # Service processes
        self.services = {}
        
        logger.info("Complete System Integration initialized")
    
    def setup_environment(self):
        """Setup complete environment"""
        logger.info("Setting up complete system environment...")
        
        try:
            # Create all necessary directories
            directories = [
                'media/images', 'media/audio', 'media/video', 'media/documents',
                'media/conversations', 'media/camera', 'media/temp',
                'training_data/images', 'training_data/audio', 'training_data/video',
                'training_data/text', 'training_data/documents',
                'models/text_models', 'models/image_models', 'models/audio_models',
                'models/multimodal_models', 'logs', 'exports'
            ]
            
            for dir_path in directories:
                Path(dir_path).mkdir(parents=True, exist_ok=True)
                logger.info(f"Created directory: {dir_path}")
            
            # Setup database
            self._setup_database()
            
            # Setup AI components
            self._setup_ai_components()
            
            logger.info("Environment setup completed")
            
        except Exception as e:
            logger.error(f"Environment setup failed: {e}")
            raise
    
    def _setup_database(self):
        """Setup database with all tables"""
        logger.info("Setting up database...")
        
        try:
            # Create all necessary tables
            tables = [
                self._create_media_files_table(),
                self._create_training_data_table(),
                self._create_models_table(),
                self._create_training_sessions_table(),
                self._create_predictions_table()
            ]
            
            cursor = self.db.connection.cursor()
            for table_sql in tables:
                try:
                    cursor.execute(table_sql)
                    logger.info("Database table created successfully")
                except Exception as e:
                    logger.warning(f"Table creation warning: {e}")
            
            self.db.connection.commit()
            self.system_status['database'] = True
            logger.info("Database setup completed")
            
        except Exception as e:
            logger.error(f"Database setup failed: {e}")
            raise
    
    def _create_media_files_table(self) -> str:
        """Create media files table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS media_files (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                filename VARCHAR(255) NOT NULL,
                file_type VARCHAR(50) NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                file_size BIGINT,
                mime_type VARCHAR(100),
                upload_time TIMESTAMP DEFAULT NOW(),
                processing_status VARCHAR(20) DEFAULT 'pending',
                ai_analysis JSONB,
                metadata JSONB,
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS media_files (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                mime_type TEXT,
                upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processing_status TEXT DEFAULT 'pending',
                ai_analysis TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_training_data_table(self) -> str:
        """Create training data table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS training_data (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                filename VARCHAR(255) NOT NULL,
                data_type VARCHAR(50) NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                metadata JSONB,
                processed_data JSONB,
                upload_time TIMESTAMP DEFAULT NOW(),
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS training_data (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                data_type TEXT NOT NULL,
                file_path TEXT NOT NULL,
                metadata TEXT,
                processed_data TEXT,
                upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_models_table(self) -> str:
        """Create models table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS ai_models (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                model_name VARCHAR(100) NOT NULL,
                model_type VARCHAR(50) NOT NULL,
                model_path VARCHAR(500),
                model_size BIGINT,
                accuracy DECIMAL(5,4),
                training_time DECIMAL(10,2),
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS ai_models (
                id TEXT PRIMARY KEY,
                model_name TEXT NOT NULL,
                model_type TEXT NOT NULL,
                model_path TEXT,
                model_size INTEGER,
                accuracy REAL,
                training_time REAL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _create_training_sessions_table(self) -> str:
        """Create training sessions table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS training_sessions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                session_name VARCHAR(100) NOT NULL,
                model_type VARCHAR(50) NOT NULL,
                status VARCHAR(20) DEFAULT 'running',
                progress INTEGER DEFAULT 0,
                epochs INTEGER DEFAULT 0,
                current_epoch INTEGER DEFAULT 0,
                loss DECIMAL(10,6),
                accuracy DECIMAL(5,4),
                start_time TIMESTAMP DEFAULT NOW(),
                end_time TIMESTAMP,
                config JSONB
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS training_sessions (
                id TEXT PRIMARY KEY,
                session_name TEXT NOT NULL,
                model_type TEXT NOT NULL,
                status TEXT DEFAULT 'running',
                progress INTEGER DEFAULT 0,
                epochs INTEGER DEFAULT 0,
                current_epoch INTEGER DEFAULT 0,
                loss REAL,
                accuracy REAL,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                config TEXT
            );
            """
    
    def _create_predictions_table(self) -> str:
        """Create predictions table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS predictions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                model_id UUID REFERENCES ai_models(id),
                input_data JSONB,
                prediction_result JSONB,
                confidence DECIMAL(5,4),
                processing_time DECIMAL(10,6),
                created_at TIMESTAMP DEFAULT NOW()
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS predictions (
                id TEXT PRIMARY KEY,
                model_id TEXT REFERENCES ai_models(id),
                input_data TEXT,
                prediction_result TEXT,
                confidence REAL,
                processing_time REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
    
    def _setup_ai_components(self):
        """Setup AI components"""
        logger.info("Setting up AI components...")
        
        try:
            # Initialize AI models
            self.ai_service.initialize_models()
            
            # Setup media system AI integration
            self.media_system._init_ai_models()
            
            # Setup AI platform
            self.ai_platform._init_ai_components()
            
            logger.info("AI components setup completed")
            
        except Exception as e:
            logger.error(f"AI components setup failed: {e}")
            raise
    
    def start_all_services(self):
        """Start all system services"""
        logger.info("Starting all system services...")
        
        try:
            # Start main system integration
            self.main_integration.setup_environment()
            self.system_status['main_system'] = True
            
            # Start media system
            self._start_media_system()
            
            # Start AI platform
            self._start_ai_platform()
            
            # Start web interfaces
            self._start_web_interfaces()
            
            logger.info("All services started successfully")
            
        except Exception as e:
            logger.error(f"Service startup failed: {e}")
            raise
    
    def _start_media_system(self):
        """Start media system"""
        try:
            # Start media system in background
            def run_media_system():
                self.media_system.run(host='0.0.0.0', port=5004, debug=False)
            
            media_thread = threading.Thread(target=run_media_system, daemon=True)
            media_thread.start()
            
            self.services['media_system'] = media_thread
            self.system_status['media_system'] = True
            
            logger.info("Media system started on port 5004")
            
        except Exception as e:
            logger.error(f"Media system startup failed: {e}")
            raise
    
    def _start_ai_platform(self):
        """Start AI platform"""
        try:
            # Start AI platform in background
            def run_ai_platform():
                self.ai_platform.run(host='0.0.0.0', port=5006, debug=False)
            
            ai_thread = threading.Thread(target=run_ai_platform, daemon=True)
            ai_thread.start()
            
            self.services['ai_platform'] = ai_thread
            self.system_status['ai_platform'] = True
            
            logger.info("AI platform started on port 5006")
            
        except Exception as e:
            logger.error(f"AI platform startup failed: {e}")
            raise
    
    def _start_web_interfaces(self):
        """Start web interfaces"""
        try:
            # Start media web interface
            def run_media_web():
                from media_web_interface import app as media_app
                media_app.run(host='0.0.0.0', port=5005, debug=False)
            
            media_web_thread = threading.Thread(target=run_media_web, daemon=True)
            media_web_thread.start()
            
            # Start AI training web interface
            def run_ai_web():
                from ai_training_web_interface import app as ai_app
                ai_app.run(host='0.0.0.0', port=5007, debug=False)
            
            ai_web_thread = threading.Thread(target=run_ai_web, daemon=True)
            ai_web_thread.start()
            
            self.services['media_web'] = media_web_thread
            self.services['ai_web'] = ai_web_thread
            self.system_status['web_interfaces'] = True
            
            logger.info("Web interfaces started on ports 5005 and 5007")
            
        except Exception as e:
            logger.error(f"Web interfaces startup failed: {e}")
            raise
    
    def run_integration_tests(self) -> Dict[str, Any]:
        """Run comprehensive integration tests"""
        logger.info("Running integration tests...")
        
        test_results = {
            'media_system': self._test_media_system(),
            'ai_platform': self._test_ai_platform(),
            'database': self._test_database(),
            'web_interfaces': self._test_web_interfaces(),
            'file_upload': self._test_file_upload(),
            'ai_training': self._test_ai_training(),
            'prediction': self._test_prediction()
        }
        
        all_passed = all(test_results.values())
        logger.info(f"Integration tests: {'PASS' if all_passed else 'FAIL'}")
        
        return test_results
    
    def _test_media_system(self) -> bool:
        """Test media system"""
        try:
            import requests
            response = requests.get('http://localhost:5004/media/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _test_ai_platform(self) -> bool:
        """Test AI platform"""
        try:
            import requests
            response = requests.get('http://localhost:5006/ai/health', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _test_database(self) -> bool:
        """Test database"""
        try:
            stats = self.db.get_database_stats()
            return isinstance(stats, dict)
        except:
            return False
    
    def _test_web_interfaces(self) -> bool:
        """Test web interfaces"""
        try:
            import requests
            media_response = requests.get('http://localhost:5005/api/health', timeout=5)
            ai_response = requests.get('http://localhost:5007/api/health', timeout=5)
            return media_response.status_code == 200 and ai_response.status_code == 200
        except:
            return False
    
    def _test_file_upload(self) -> bool:
        """Test file upload"""
        try:
            # Create test file
            test_file = Path('test_upload.txt')
            test_file.write_text('Test content')
            
            # Test upload
            import requests
            with open(test_file, 'rb') as f:
                files = {'file': f}
                response = requests.post('http://localhost:5004/media/upload', files=files)
            
            # Clean up
            test_file.unlink()
            
            return response.status_code == 200
        except:
            return False
    
    def _test_ai_training(self) -> bool:
        """Test AI training"""
        try:
            import requests
            response = requests.post('http://localhost:5006/ai/auto-train', timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _test_prediction(self) -> bool:
        """Test prediction"""
        try:
            import requests
            response = requests.post('http://localhost:5006/ai/predict', 
                                   json={'model_type': 'text', 'input': 'Hello world'}, 
                                   timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def generate_system_report(self) -> Dict[str, Any]:
        """Generate comprehensive system report"""
        logger.info("Generating system report...")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'system_status': self.system_status,
            'test_results': self.run_integration_tests(),
            'services': {
                'media_system': 'http://localhost:5004',
                'media_web': 'http://localhost:5005',
                'ai_platform': 'http://localhost:5006',
                'ai_web': 'http://localhost:5007',
                'main_system': 'http://localhost:8080'
            },
            'capabilities': {
                'file_upload': True,
                'media_processing': True,
                'ai_training': True,
                'prediction': True,
                'multimodal_learning': True,
                'real_time_processing': True
            },
            'supported_formats': {
                'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff'],
                'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg'],
                'video': ['.mp4', '.avi', '.mov', '.wmv', '.flv'],
                'documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf']
            }
        }
        
        # Save report
        report_path = Path('logs/complete_system_report.json')
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"System report saved to: {report_path}")
        return report
    
    def run_complete_system(self):
        """Run complete system"""
        logger.info("Starting complete system...")
        
        try:
            # Setup environment
            self.setup_environment()
            
            # Start all services
            self.start_all_services()
            
            # Run tests
            test_results = self.run_integration_tests()
            
            # Generate report
            report = self.generate_system_report()
            
            logger.info("🎉 Complete system started successfully!")
            logger.info("📱 Media Web Interface: http://localhost:5005")
            logger.info("🤖 AI Training Interface: http://localhost:5007")
            logger.info("🔧 Media API: http://localhost:5004")
            logger.info("🧠 AI Platform API: http://localhost:5006")
            logger.info("🏥 Main System: http://localhost:8080")
            
            return {
                'success': True,
                'test_results': test_results,
                'report': report
            }
            
        except Exception as e:
            logger.error(f"Complete system startup failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }

def main():
    """Main entry point"""
    integration = CompleteSystemIntegration()
    result = integration.run_complete_system()
    
    if result['success']:
        logger.info("🎉 Complete system integration successful!")
        logger.info("📱 Media Web Interface: http://localhost:5005")
        logger.info("🤖 AI Training Interface: http://localhost:5007")
        logger.info("🔧 Media API: http://localhost:5004")
        logger.info("🧠 AI Platform API: http://localhost:5006")
        logger.info("🏥 Main System: http://localhost:8080")
        
        # Keep the system running
        try:
            while True:
                time.sleep(60)  # Check every minute
                logger.info("System is running...")
        except KeyboardInterrupt:
            logger.info("Shutting down system...")
    else:
        logger.error(f"❌ System startup failed: {result['error']}")
        sys.exit(1)

if __name__ == "__main__":
    main() 