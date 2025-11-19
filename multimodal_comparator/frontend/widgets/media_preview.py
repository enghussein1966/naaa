"""
Media preview widget for displaying file previews
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QScrollArea
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont
from pathlib import Path

class MediaPreview(QWidget):
    """Widget for previewing media files"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface"""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Title label
        self.title_label = QLabel("No file selected")
        font = QFont()
        font.setBold(True)
        self.title_label.setFont(font)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)
        
        # Scroll area for content
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)
        
        # Content widget
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.scroll_area.setWidget(self.content_widget)
        
        # Preview label (for images)
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(250, 200)
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ccc;
                background-color: #f9f9f9;
            }
        """)
        self.content_layout.addWidget(self.preview_label)
        
        # Text preview (for text files)
        self.text_preview = QTextEdit()
        self.text_preview.setReadOnly(True)
        self.text_preview.setMaximumHeight(200)
        self.text_preview.hide()
        self.content_layout.addWidget(self.text_preview)
        
        # Info label
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.addWidget(self.info_label)
    
    def show_preview(self, file_path: str, file_type: str):
        """Show preview of a file"""
        path = Path(file_path)
        self.title_label.setText(path.name)
        
        # Hide all preview widgets first
        self.preview_label.hide()
        self.text_preview.hide()
        
        try:
            if file_type == "image":
                self._show_image_preview(path)
            elif file_type == "text":
                self._show_text_preview(path)
            elif file_type == "audio":
                self._show_audio_preview(path)
            elif file_type == "video":
                self._show_video_preview(path)
            else:
                self._show_generic_preview(path)
                
        except Exception as e:
            self.info_label.setText(f"Error loading preview: {str(e)}")
    
    def _show_image_preview(self, path: Path):
        """Show image preview"""
        try:
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                # Scale image to fit preview area
                scaled_pixmap = pixmap.scaled(
                    250, 200, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                self.preview_label.setPixmap(scaled_pixmap)
                self.preview_label.show()
                
                # Show image info
                info_text = f"""
                <b>Image Information:</b><br>
                Size: {pixmap.width()} x {pixmap.height()} pixels<br>
                File size: {self._format_file_size(path.stat().st_size)}<br>
                Format: {path.suffix.upper()}
                """
                self.info_label.setText(info_text)
            else:
                self.preview_label.setText("Cannot load image")
                self.preview_label.show()
                
        except Exception as e:
            self.preview_label.setText(f"Error: {str(e)}")
            self.preview_label.show()
    
    def _show_text_preview(self, path: Path):
        """Show text preview"""
        try:
            # Read first part of text file
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(1000)  # First 1000 characters
                if len(content) == 1000:
                    content += "\\n... (truncated)"
                
                self.text_preview.setPlainText(content)
                self.text_preview.show()
                
                # Show text info
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    full_content = f.read()
                    
                info_text = f"""
                <b>Text Information:</b><br>
                Characters: {len(full_content):,}<br>
                Words: {len(full_content.split()):,}<br>
                Lines: {len(full_content.splitlines()):,}<br>
                File size: {self._format_file_size(path.stat().st_size)}
                """
                self.info_label.setText(info_text)
                
        except Exception as e:
            self.text_preview.setPlainText(f"Error loading text: {str(e)}")
            self.text_preview.show()
    
    def _show_audio_preview(self, path: Path):
        """Show audio preview placeholder"""
        self.preview_label.setText("🎵\\n\\nAudio File\\n\\n(Preview not available)")
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ccc;
                background-color: #f9f9f9;
                font-size: 14px;
                color: #666;
            }
        """)
        self.preview_label.show()
        
        # Show audio info
        info_text = f"""
        <b>Audio Information:</b><br>
        File: {path.name}<br>
        Format: {path.suffix.upper()}<br>
        File size: {self._format_file_size(path.stat().st_size)}<br>
        <i>Audio preview not yet implemented</i>
        """
        self.info_label.setText(info_text)
    
    def _show_video_preview(self, path: Path):
        """Show video preview placeholder"""
        self.preview_label.setText("🎬\\n\\nVideo File\\n\\n(Preview not available)")
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ccc;
                background-color: #f9f9f9;
                font-size: 14px;
                color: #666;
            }
        """)
        self.preview_label.show()
        
        # Show video info
        info_text = f"""
        <b>Video Information:</b><br>
        File: {path.name}<br>
        Format: {path.suffix.upper()}<br>
        File size: {self._format_file_size(path.stat().st_size)}<br>
        <i>Video preview not yet implemented</i>
        """
        self.info_label.setText(info_text)
    
    def _show_generic_preview(self, path: Path):
        """Show generic file preview"""
        self.preview_label.setText(f"📄\\n\\n{path.suffix.upper() or 'File'}\\n\\n(No preview available)")
        self.preview_label.setStyleSheet("""
            QLabel {
                border: 1px solid #ccc;
                background-color: #f9f9f9;
                font-size: 14px;
                color: #666;
            }
        """)
        self.preview_label.show()
        
        # Show file info
        info_text = f"""
        <b>File Information:</b><br>
        Name: {path.name}<br>
        Type: {path.suffix.upper() or 'Unknown'}<br>
        File size: {self._format_file_size(path.stat().st_size)}
        """
        self.info_label.setText(info_text)
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
    
    def clear(self):
        """Clear the preview"""
        self.title_label.setText("No file selected")
        self.preview_label.clear()
        self.preview_label.setText("")
        self.preview_label.hide()
        self.text_preview.clear()
        self.text_preview.hide()
        self.info_label.clear()