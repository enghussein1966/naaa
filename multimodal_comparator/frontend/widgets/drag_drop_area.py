"""
Drag and drop area widget for file uploads
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog
from PyQt6.QtCore import Qt, pyqtSignal, QMimeData
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QPalette, QFont

class DragDropArea(QWidget):
    """Widget for drag and drop file uploads"""
    
    files_dropped = pyqtSignal(list)  # Signal emitted when files are dropped
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Create main label
        self.main_label = QLabel("Drag & Drop Files Here")
        self.main_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Style the label
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.main_label.setFont(font)
        
        layout.addWidget(self.main_label)
        
        # Create sub label
        self.sub_label = QLabel("or click to browse files")
        self.sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.sub_label)
        
        # Create browse button
        self.browse_button = QPushButton("Browse Files")
        self.browse_button.clicked.connect(self.browse_files)
        layout.addWidget(self.browse_button)
        
        # Set minimum size and styling
        self.setMinimumHeight(150)
        self.setStyleSheet("""
            DragDropArea {
                border: 2px dashed #aaa;
                border-radius: 10px;
                background-color: #f9f9f9;
            }
            DragDropArea:hover {
                border-color: #555;
                background-color: #f0f0f0;
            }
        """)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            event.accept()
            # Visual feedback
            self.setStyleSheet("""
                DragDropArea {
                    border: 2px solid #4CAF50;
                    border-radius: 10px;
                    background-color: #e8f5e8;
                }
            """)
        else:
            event.ignore()
    
    def dragLeaveEvent(self, event):
        """Handle drag leave event"""
        # Reset styling
        self.setStyleSheet("""
            DragDropArea {
                border: 2px dashed #aaa;
                border-radius: 10px;
                background-color: #f9f9f9;
            }
            DragDropArea:hover {
                border-color: #555;
                background-color: #f0f0f0;
            }
        """)
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event"""
        # Reset styling
        self.dragLeaveEvent(None)
        
        # Get file paths
        file_paths = []
        for url in event.mimeData().urls():
            if url.isLocalFile():
                file_paths.append(url.toLocalFile())
        
        if file_paths:
            self.files_dropped.emit(file_paths)
        
        event.accept()
    
    def browse_files(self):
        """Open file browser dialog"""
        file_dialog = QFileDialog()
        file_paths, _ = file_dialog.getOpenFileNames(
            self,
            "Select files to upload",
            "",
            "All supported files (*.jpg *.jpeg *.png *.bmp *.tiff *.webp *.mp4 *.avi *.mov *.mkv *.webm *.mp3 *.wav *.flac *.aac *.ogg *.txt *.md *.rtf *.doc *.docx);;All files (*.*)"
        )
        
        if file_paths:
            self.files_dropped.emit(file_paths)