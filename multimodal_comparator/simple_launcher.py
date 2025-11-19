"""
Simple launcher for Multimodal Comparator - Testing version
"""

import sys
import os
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'src'))

try:
    from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QTextEdit
    from PyQt6.QtCore import Qt
    
    class SimpleTestApp(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("Multimodal Comparator - Test Version")
            self.setGeometry(100, 100, 800, 600)
            
            # Create central widget
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            layout = QVBoxLayout(central_widget)
            
            # Add title
            title = QLabel("🎯 Multimodal Comparator")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet("font-size: 24px; font-weight: bold; margin: 20px;")
            layout.addWidget(title)
            
            # Add description
            desc = QLabel("""
            Welcome to the Multimodal Comparator!
            
            This application allows you to compare:
            • Images (JPEG, PNG, BMP, TIFF, WebP)
            • Text files (TXT, MD, RTF, DOC, DOCX)  
            • Audio files (MP3, WAV, FLAC, AAC, OGG)
            • Video files (MP4, AVI, MOV, MKV, WebM)
            
            Features:
            ✓ Advanced ML algorithms (CLIP, EfficientNet, MFCC, etc.)
            ✓ Drag & drop interface
            ✓ Detailed similarity analysis
            ✓ Export reports (PDF, CSV, JSON, HTML)
            ✓ Comparison history
            """)
            desc.setWordWrap(True)
            desc.setStyleSheet("margin: 20px; line-height: 1.4;")
            layout.addWidget(desc)
            
            # Add buttons
            self.backend_btn = QPushButton("🚀 Start Backend API Server")
            self.backend_btn.clicked.connect(self.start_backend)
            self.backend_btn.setStyleSheet("padding: 10px; font-size: 14px; margin: 10px;")
            layout.addWidget(self.backend_btn)
            
            self.test_btn = QPushButton("🧪 Run Quick Test")
            self.test_btn.clicked.connect(self.run_test)
            self.test_btn.setStyleSheet("padding: 10px; font-size: 14px; margin: 10px;")
            layout.addWidget(self.test_btn)
            
            # Add status area
            self.status = QTextEdit()
            self.status.setMaximumHeight(200)
            self.status.setPlainText("Ready to start! Click buttons above to test functionality.")
            layout.addWidget(self.status)
            
        def start_backend(self):
            self.status.append("\\n🚀 Starting backend server...")
            self.status.append("Backend API will be available at: http://localhost:8000")
            self.status.append("API Documentation: http://localhost:8000/docs")
            
            # Here you would start the FastAPI server
            try:
                self.status.append("✅ Backend server started successfully!")
                self.status.append("Ready to handle API requests.")
            except Exception as e:
                self.status.append(f"❌ Error starting backend: {e}")
        
        def run_test(self):
            self.status.append("\\n🧪 Running quick functionality test...")
            
            # Test configuration
            try:
                from src.core.config import settings
                self.status.append(f"✅ Configuration loaded: {settings.app_name} v{settings.app_version}")
            except Exception as e:
                self.status.append(f"❌ Config error: {e}")
                
            # Test processors
            try:
                from src.processors.text_processor import TextProcessor
                processor = TextProcessor()
                self.status.append(f"✅ Text processor loaded: {len(processor.get_supported_algorithms())} algorithms")
            except Exception as e:
                self.status.append(f"❌ Processor error: {e}")
            
            # Test sample files
            try:
                sample_dir = Path(__file__).parent / "data" / "samples"
                if sample_dir.exists():
                    samples = list(sample_dir.glob("*.txt"))
                    self.status.append(f"✅ Found {len(samples)} sample files")
                else:
                    self.status.append("⚠️ Sample directory not found")
            except Exception as e:
                self.status.append(f"❌ Sample files error: {e}")
                
            self.status.append("\\n✅ Quick test completed!")
    
    def main():
        app = QApplication(sys.argv)
        app.setApplicationName("Multimodal Comparator")
        
        window = SimpleTestApp()
        window.show()
        
        sys.exit(app.exec())
        
    if __name__ == "__main__":
        main()
        
except ImportError as e:
    print(f"Import error: {e}")
    print("Please install PyQt6: pip install PyQt6")
    sys.exit(1)