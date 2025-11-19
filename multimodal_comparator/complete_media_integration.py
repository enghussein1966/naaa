#!/usr/bin/env python3
"""
Complete Media Integration with Medical AI System
التكامل الكامل لنظام الوسائط مع نظام الذكاء الاصطناعي الطبي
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
from advanced_system_integration import AdvancedSystemIntegration
from advanced_database_integration import get_advanced_database
from advanced_ai_models_service import get_advanced_ai_service
from advanced_integration_config import get_advanced_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/complete_media_integration.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class CompleteMediaIntegration:
    """Complete Media Integration with Medical AI System"""
    
    def __init__(self):
        self.config = get_advanced_config()
        self.db = get_advanced_database()
        self.ai_service = get_advanced_ai_service()
        self.media_system = get_media_system()
        self.main_integration = AdvancedSystemIntegration()
        
        # Integration status
        self.integration_status = {
            'media_system': False,
            'database': False,
            'ai_models': False,
            'main_system': False,
            'web_interface': False
        }
        
        logger.info("Complete Media Integration initialized")
    
    def setup_media_directories(self):
        """Setup all media directories"""
        logger.info("Setting up media directories...")
        
        media_dirs = [
            'media/images',
            'media/audio', 
            'media/video',
            'media/documents',
            'media/conversations',
            'media/camera',
            'media/temp',
            'media/medical_images',
            'media/training_data',
            'media/models',
            'media/exports',
            'logs'
        ]
        
        for dir_path in media_dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")
    
    def integrate_with_database(self):
        """Integrate media system with database"""
        logger.info("Integrating media system with database...")
        
        try:
            # Create media-related tables if they don't exist
            media_tables = [
                self._create_media_files_table(),
                self._create_media_processing_table(),
                self._create_media_training_table(),
                self._create_media_conversations_table()
            ]
            
            # Execute table creation
            cursor = self.db.connection.cursor()
            for table_sql in media_tables:
                try:
                    cursor.execute(table_sql)
                    logger.info("Media table created successfully")
                except Exception as e:
                    logger.warning(f"Table creation warning: {e}")
            
            self.db.connection.commit()
            self.integration_status['database'] = True
            logger.info("Database integration completed")
            
        except Exception as e:
            logger.error(f"Database integration failed: {e}")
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
    
    def _create_media_processing_table(self) -> str:
        """Create media processing table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS media_processing (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                file_id UUID REFERENCES media_files(id),
                processing_type VARCHAR(50) NOT NULL,
                status VARCHAR(20) DEFAULT 'processing',
                result JSONB,
                processing_time DECIMAL(10,2),
                error_message TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                completed_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS media_processing (
                id TEXT PRIMARY KEY,
                file_id TEXT REFERENCES media_files(id),
                processing_type TEXT NOT NULL,
                status TEXT DEFAULT 'processing',
                result TEXT,
                processing_time REAL,
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            );
            """
    
    def _create_media_training_table(self) -> str:
        """Create media training table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS media_training (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                model_name VARCHAR(100) NOT NULL,
                model_type VARCHAR(50) NOT NULL,
                training_data JSONB,
                status VARCHAR(20) DEFAULT 'pending',
                progress INTEGER DEFAULT 0,
                accuracy DECIMAL(5,4),
                training_time DECIMAL(10,2),
                model_path VARCHAR(500),
                created_at TIMESTAMP DEFAULT NOW(),
                completed_at TIMESTAMP
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS media_training (
                id TEXT PRIMARY KEY,
                model_name TEXT NOT NULL,
                model_type TEXT NOT NULL,
                training_data TEXT,
                status TEXT DEFAULT 'pending',
                progress INTEGER DEFAULT 0,
                accuracy REAL,
                training_time REAL,
                model_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            );
            """
    
    def _create_media_conversations_table(self) -> str:
        """Create media conversations table"""
        if self.db.db_type == 'postgresql':
            return """
            CREATE TABLE IF NOT EXISTS media_conversations (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                session_id UUID NOT NULL,
                message_type VARCHAR(20) NOT NULL,
                sender VARCHAR(50) NOT NULL,
                content TEXT NOT NULL,
                media_attachments JSONB,
                timestamp TIMESTAMP DEFAULT NOW(),
                metadata JSONB
            );
            """
        else:
            return """
            CREATE TABLE IF NOT EXISTS media_conversations (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                message_type TEXT NOT NULL,
                sender TEXT NOT NULL,
                content TEXT NOT NULL,
                media_attachments TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT
            );
            """
    
    def integrate_with_ai_models(self):
        """Integrate media system with AI models"""
        logger.info("Integrating media system with AI models...")
        
        try:
            # Register media processing functions with AI service
            self.ai_service.media_processing = {
                'image_analysis': self._process_image_with_ai,
                'audio_analysis': self._process_audio_with_ai,
                'video_analysis': self._process_video_with_ai,
                'document_analysis': self._process_document_with_ai,
                'conversation_analysis': self._process_conversation_with_ai
            }
            
            self.integration_status['ai_models'] = True
            logger.info("AI models integration completed")
            
        except Exception as e:
            logger.error(f"AI models integration failed: {e}")
            raise
    
    def _process_image_with_ai(self, image_path: str, processing_type: str = 'general') -> Dict[str, Any]:
        """Process image with AI models"""
        try:
            # Use the media system's image processing
            result = self.media_system._process_image_ai(image_path, processing_type)
            
            # Enhance with medical AI if it's a medical image
            if processing_type == 'medical':
                medical_analysis = self._enhance_with_medical_ai(result, 'image')
                result['medical_analysis'] = medical_analysis
            
            return result
            
        except Exception as e:
            logger.error(f"Image AI processing failed: {e}")
            return {'error': str(e)}
    
    def _process_audio_with_ai(self, audio_path: str, processing_type: str = 'speech_recognition') -> Dict[str, Any]:
        """Process audio with AI models"""
        try:
            # Use the media system's audio processing
            result = self.media_system._process_audio_ai(audio_path, processing_type)
            
            # Enhance with medical AI for medical audio
            if processing_type == 'medical_audio':
                medical_analysis = self._enhance_with_medical_ai(result, 'audio')
                result['medical_analysis'] = medical_analysis
            
            return result
            
        except Exception as e:
            logger.error(f"Audio AI processing failed: {e}")
            return {'error': str(e)}
    
    def _process_video_with_ai(self, video_path: str, processing_type: str = 'frame_extraction') -> Dict[str, Any]:
        """Process video with AI models"""
        try:
            # Use the media system's video processing
            result = self.media_system._process_video_ai(video_path, processing_type)
            
            # Enhance with medical AI for medical videos
            if processing_type == 'medical_video':
                medical_analysis = self._enhance_with_medical_ai(result, 'video')
                result['medical_analysis'] = medical_analysis
            
            return result
            
        except Exception as e:
            logger.error(f"Video AI processing failed: {e}")
            return {'error': str(e)}
    
    def _process_document_with_ai(self, document_path: str, processing_type: str = 'text_extraction') -> Dict[str, Any]:
        """Process document with AI models"""
        try:
            # Basic document analysis
            result = self.media_system._analyze_document(Path(document_path))
            
            # Add AI-powered text analysis
            if processing_type == 'medical_document':
                medical_analysis = self._enhance_with_medical_ai(result, 'document')
                result['medical_analysis'] = medical_analysis
            
            return result
            
        except Exception as e:
            logger.error(f"Document AI processing failed: {e}")
            return {'error': str(e)}
    
    def _process_conversation_with_ai(self, conversation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process conversation with AI models"""
        try:
            # Analyze conversation sentiment and content
            analysis = {
                'sentiment': self._analyze_sentiment(conversation_data.get('content', '')),
                'topics': self._extract_topics(conversation_data.get('content', '')),
                'medical_keywords': self._extract_medical_keywords(conversation_data.get('content', '')),
                'urgency_level': self._assess_urgency(conversation_data.get('content', ''))
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Conversation AI processing failed: {e}")
            return {'error': str(e)}
    
    def _enhance_with_medical_ai(self, base_result: Dict[str, Any], media_type: str) -> Dict[str, Any]:
        """Enhance results with medical AI analysis"""
        try:
            medical_analysis = {
                'media_type': media_type,
                'medical_relevance': self._assess_medical_relevance(base_result),
                'diagnostic_potential': self._assess_diagnostic_potential(base_result),
                'recommendations': self._generate_medical_recommendations(base_result, media_type)
            }
            
            return medical_analysis
            
        except Exception as e:
            logger.error(f"Medical AI enhancement failed: {e}")
            return {'error': str(e)}
    
    def _analyze_sentiment(self, text: str) -> str:
        """Analyze text sentiment"""
        # Simple sentiment analysis (in real implementation, use advanced NLP)
        positive_words = ['جيد', 'ممتاز', 'رائع', 'مريح', 'صحي', 'good', 'excellent', 'great']
        negative_words = ['سيء', 'مؤلم', 'مزعج', 'مريض', 'bad', 'painful', 'sick']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics from text"""
        # Simple topic extraction (in real implementation, use advanced NLP)
        topics = []
        medical_keywords = ['ألم', 'حمى', 'سعال', 'صداع', 'pain', 'fever', 'cough', 'headache']
        
        for keyword in medical_keywords:
            if keyword in text.lower():
                topics.append(keyword)
        
        return topics
    
    def _extract_medical_keywords(self, text: str) -> List[str]:
        """Extract medical keywords from text"""
        medical_keywords = [
            'ألم', 'حمى', 'سعال', 'صداع', 'غثيان', 'قيء', 'إسهال', 'إمساك',
            'دوار', 'تعب', 'ضعف', 'تورم', 'احمرار', 'حكة', 'طفح',
            'pain', 'fever', 'cough', 'headache', 'nausea', 'vomiting', 'diarrhea', 'constipation',
            'dizziness', 'fatigue', 'weakness', 'swelling', 'redness', 'itching', 'rash'
        ]
        
        found_keywords = []
        text_lower = text.lower()
        
        for keyword in medical_keywords:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        return found_keywords
    
    def _assess_urgency(self, text: str) -> str:
        """Assess urgency level of medical content"""
        urgent_keywords = ['طارئ', 'خطير', 'مهدد للحياة', 'emergency', 'critical', 'life-threatening']
        moderate_keywords = ['مهم', 'يحتاج عناية', 'important', 'needs attention']
        
        text_lower = text.lower()
        
        for keyword in urgent_keywords:
            if keyword in text_lower:
                return 'urgent'
        
        for keyword in moderate_keywords:
            if keyword in text_lower:
                return 'moderate'
        
        return 'low'
    
    def _assess_medical_relevance(self, result: Dict[str, Any]) -> float:
        """Assess medical relevance of media content"""
        # Simple relevance scoring (0-1)
        relevance_score = 0.0
        
        # Check for medical indicators in the result
        if 'medical_analysis' in result:
            relevance_score += 0.5
        
        if 'diagnosis' in result:
            relevance_score += 0.3
        
        if 'symptoms' in result:
            relevance_score += 0.2
        
        return min(relevance_score, 1.0)
    
    def _assess_diagnostic_potential(self, result: Dict[str, Any]) -> float:
        """Assess diagnostic potential of media content"""
        # Simple diagnostic potential scoring (0-1)
        diagnostic_score = 0.0
        
        # Check for diagnostic indicators
        if 'confidence_score' in result:
            diagnostic_score += result['confidence_score'] * 0.4
        
        if 'prediction' in result:
            diagnostic_score += 0.3
        
        if 'analysis' in result:
            diagnostic_score += 0.2
        
        if 'features' in result:
            diagnostic_score += 0.1
        
        return min(diagnostic_score, 1.0)
    
    def _generate_medical_recommendations(self, result: Dict[str, Any], media_type: str) -> List[str]:
        """Generate medical recommendations based on analysis"""
        recommendations = []
        
        if media_type == 'image':
            if 'medical_analysis' in result:
                recommendations.append("يوصى بمراجعة طبيب متخصص")
                recommendations.append("إجراء فحوصات إضافية مطلوبة")
        
        elif media_type == 'audio':
            if 'speech_text' in result:
                recommendations.append("تحليل النص الصوتي مكتمل")
                recommendations.append("يمكن استخدام النص للتحليل الطبي")
        
        elif media_type == 'video':
            if 'frames' in result:
                recommendations.append("تم استخراج الإطارات بنجاح")
                recommendations.append("يمكن تحليل كل إطار بشكل منفصل")
        
        elif media_type == 'document':
            if 'text_length' in result and result['text_length'] > 0:
                recommendations.append("تم استخراج النص من المستند")
                recommendations.append("يمكن تحليل المحتوى الطبي")
        
        return recommendations
    
    def integrate_with_main_system(self):
        """Integrate with main medical AI system"""
        logger.info("Integrating with main medical AI system...")
        
        try:
            # Start main system integration
            self.main_integration.setup_environment()
            
            # Add media system to main integration
            self.main_integration.media_system = self.media_system
            
            # Update main system configuration
            self.config.media_integration = {
                'enabled': True,
                'port': 5004,
                'web_interface_port': 5005,
                'supported_formats': self.media_system.supported_formats
            }
            
            self.integration_status['main_system'] = True
            logger.info("Main system integration completed")
            
        except Exception as e:
            logger.error(f"Main system integration failed: {e}")
            raise
    
    def start_web_interface(self):
        """Start the web interface"""
        logger.info("Starting web interface...")
        
        try:
            # Import and start web interface
            from media_web_interface import app as web_app
            
            # Start web interface in background thread
            def run_web_interface():
                web_app.run(host='0.0.0.0', port=5005, debug=False)
            
            web_thread = threading.Thread(target=run_web_interface, daemon=True)
            web_thread.start()
            
            self.integration_status['web_interface'] = True
            logger.info("Web interface started on port 5005")
            
        except Exception as e:
            logger.error(f"Web interface start failed: {e}")
            raise
    
    def run_integration_tests(self) -> Dict[str, Any]:
        """Run comprehensive integration tests"""
        logger.info("Running integration tests...")
        
        test_results = {
            'media_system': self._test_media_system(),
            'database_integration': self._test_database_integration(),
            'ai_integration': self._test_ai_integration(),
            'web_interface': self._test_web_interface(),
            'file_upload': self._test_file_upload(),
            'camera_functionality': self._test_camera_functionality(),
            'audio_recording': self._test_audio_recording(),
            'conversation_system': self._test_conversation_system()
        }
        
        all_passed = all(test_results.values())
        logger.info(f"Integration tests: {'PASS' if all_passed else 'FAIL'}")
        
        return test_results
    
    def _test_media_system(self) -> bool:
        """Test media system functionality"""
        try:
            # Test media system initialization
            assert self.media_system is not None
            assert hasattr(self.media_system, 'supported_formats')
            assert hasattr(self.media_system, '_analyze_image')
            
            logger.info("Media system test passed")
            return True
            
        except Exception as e:
            logger.error(f"Media system test failed: {e}")
            return False
    
    def _test_database_integration(self) -> bool:
        """Test database integration"""
        try:
            # Test database connection
            stats = self.db.get_database_stats()
            assert isinstance(stats, dict)
            
            logger.info("Database integration test passed")
            return True
            
        except Exception as e:
            logger.error(f"Database integration test failed: {e}")
            return False
    
    def _test_ai_integration(self) -> bool:
        """Test AI integration"""
        try:
            # Test AI service
            models = self.ai_service.list_models()
            assert isinstance(models, list)
            
            logger.info("AI integration test passed")
            return True
            
        except Exception as e:
            logger.error(f"AI integration test failed: {e}")
            return False
    
    def _test_web_interface(self) -> bool:
        """Test web interface"""
        try:
            import requests
            
            # Test web interface health
            response = requests.get('http://localhost:5005/api/health', timeout=5)
            assert response.status_code == 200
            
            logger.info("Web interface test passed")
            return True
            
        except Exception as e:
            logger.error(f"Web interface test failed: {e}")
            return False
    
    def _test_file_upload(self) -> bool:
        """Test file upload functionality"""
        try:
            # Create test file
            test_file_path = Path('media/temp/test_upload.txt')
            test_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(test_file_path, 'w') as f:
                f.write("Test file content")
            
            # Test file processing
            result = self.media_system._process_uploaded_file(test_file_path, 'documents')
            assert isinstance(result, dict)
            
            # Clean up
            test_file_path.unlink()
            
            logger.info("File upload test passed")
            return True
            
        except Exception as e:
            logger.error(f"File upload test failed: {e}")
            return False
    
    def _test_camera_functionality(self) -> bool:
        """Test camera functionality"""
        try:
            # Test camera start
            result = self.media_system._start_camera_capture()
            assert isinstance(result, dict)
            
            # Test camera stop
            stop_result = self.media_system._stop_camera_capture()
            assert isinstance(stop_result, dict)
            
            logger.info("Camera functionality test passed")
            return True
            
        except Exception as e:
            logger.error(f"Camera functionality test failed: {e}")
            return False
    
    def _test_audio_recording(self) -> bool:
        """Test audio recording functionality"""
        try:
            # Test audio start
            result = self.media_system._start_audio_recording()
            assert isinstance(result, dict)
            
            # Test audio stop
            stop_result = self.media_system._stop_audio_recording()
            assert isinstance(stop_result, dict)
            
            logger.info("Audio recording test passed")
            return True
            
        except Exception as e:
            logger.error(f"Audio recording test failed: {e}")
            return False
    
    def _test_conversation_system(self) -> bool:
        """Test conversation system"""
        try:
            # Test conversation start
            session_id = self.media_system._start_conversation_session({
                'participants': ['user', 'ai'],
                'topic': 'Test conversation'
            })
            assert isinstance(session_id, str)
            
            # Test message addition
            result = self.media_system._add_conversation_message({
                'session_id': session_id,
                'message': 'Test message',
                'sender': 'user',
                'type': 'text'
            })
            assert isinstance(result, dict)
            
            logger.info("Conversation system test passed")
            return True
            
        except Exception as e:
            logger.error(f"Conversation system test failed: {e}")
            return False
    
    def generate_integration_report(self) -> Dict[str, Any]:
        """Generate comprehensive integration report"""
        logger.info("Generating integration report...")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'integration_status': self.integration_status,
            'test_results': self.run_integration_tests(),
            'system_info': {
                'media_system_version': '1.0.0',
                'main_system_version': '1.0.0',
                'database_type': self.db.db_type,
                'supported_formats': self.media_system.supported_formats
            },
            'endpoints': {
                'media_system': 'http://localhost:5004',
                'web_interface': 'http://localhost:5005',
                'main_system': 'http://localhost:8080'
            },
            'capabilities': {
                'file_upload': True,
                'camera_capture': True,
                'audio_recording': True,
                'video_processing': True,
                'conversation_system': True,
                'ai_processing': True,
                'medical_analysis': True
            }
        }
        
        # Save report
        report_path = Path('logs/media_integration_report.json')
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Integration report saved to: {report_path}")
        return report
    
    def run_complete_integration(self):
        """Run complete media integration"""
        logger.info("Starting complete media integration...")
        
        try:
            # Setup directories
            self.setup_media_directories()
            
            # Integrate with database
            self.integrate_with_database()
            
            # Integrate with AI models
            self.integrate_with_ai_models()
            
            # Integrate with main system
            self.integrate_with_main_system()
            
            # Start web interface
            self.start_web_interface()
            
            # Run tests
            test_results = self.run_integration_tests()
            
            # Generate report
            report = self.generate_integration_report()
            
            logger.info("Complete media integration successful!")
            logger.info(f"Web interface available at: http://localhost:5005")
            logger.info(f"Media system API available at: http://localhost:5004")
            
            return {
                'success': True,
                'test_results': test_results,
                'report': report
            }
            
        except Exception as e:
            logger.error(f"Complete media integration failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }

def main():
    """Main entry point"""
    integration = CompleteMediaIntegration()
    result = integration.run_complete_integration()
    
    if result['success']:
        logger.info("🎉 Media integration completed successfully!")
        logger.info("📱 Web interface: http://localhost:5005")
        logger.info("🔧 Media API: http://localhost:5004")
        logger.info("🏥 Main system: http://localhost:8080")
    else:
        logger.error(f"❌ Media integration failed: {result['error']}")
        sys.exit(1)

if __name__ == "__main__":
    main() 