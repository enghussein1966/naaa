"""
Main GUI window for the Multimodal Comparator application
"""

import sys
import asyncio
from typing import List, Optional, Dict, Any
from pathlib import Path
import logging

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QSplitter, QTextEdit, QLabel, QPushButton, QProgressBar,
    QComboBox, QListWidget, QListWidgetItem, QMessageBox, QFileDialog,
    QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QStatusBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QAction, QIcon, QPixmap

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from frontend.widgets.drag_drop_area import DragDropArea
from frontend.widgets.media_preview import MediaPreview
from frontend.widgets.comparison_results import ComparisonResults
from src.core.config import settings
from database.connection import get_database_manager, init_database

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MultimodalComparatorApp(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.media_items = []
        self.current_comparison = None
        self.selected_items = []
        
        self.init_ui()
        self.init_database()
        self.setup_connections()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle(f"{settings.app_name} v{settings.app_version}")
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create toolbar
        self.create_toolbar()
        
        # Create main content area
        self.create_main_content(main_layout)
        
        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def create_menu_bar(self):
        """Create the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('&File')
        
        upload_action = QAction('&Upload Files', self)
        upload_action.setShortcut('Ctrl+O')
        upload_action.triggered.connect(self.upload_files)
        file_menu.addAction(upload_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('E&xit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu('&Tools')
        
        compare_action = QAction('&Compare Selected', self)
        compare_action.setShortcut('Ctrl+R')
        compare_action.triggered.connect(self.start_comparison)
        tools_menu.addAction(compare_action)
        
        # Help menu
        help_menu = menubar.addMenu('&Help')
        
        about_action = QAction('&About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_toolbar(self):
        """Create the toolbar"""
        toolbar = self.addToolBar('Main')
        
        # Upload button
        upload_btn = QPushButton('Upload Files')
        upload_btn.clicked.connect(self.upload_files)
        toolbar.addWidget(upload_btn)
        
        toolbar.addSeparator()
        
        # Compare button
        self.compare_btn = QPushButton('Compare Selected')
        self.compare_btn.clicked.connect(self.start_comparison)
        self.compare_btn.setEnabled(False)
        toolbar.addWidget(self.compare_btn)
        
        toolbar.addSeparator()
        
        # Algorithm selection
        toolbar.addWidget(QLabel('Algorithm:'))
        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(['Auto', 'Fast', 'Comprehensive'])
        toolbar.addWidget(self.algorithm_combo)
        
        toolbar.addSeparator()
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        toolbar.addWidget(self.progress_bar)
    
    def create_main_content(self, main_layout):
        """Create the main content area"""
        # Create horizontal splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - File management
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - Comparison and results
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # Set splitter proportions
        splitter.setSizes([400, 1000])
    
    def create_left_panel(self) -> QWidget:
        """Create the left panel with file management"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Upload area
        upload_group = QGroupBox("Upload Files")
        upload_layout = QVBoxLayout(upload_group)
        
        self.drag_drop_area = DragDropArea()
        self.drag_drop_area.files_dropped.connect(self.handle_files_dropped)
        upload_layout.addWidget(self.drag_drop_area)
        
        layout.addWidget(upload_group)
        
        # Media library
        library_group = QGroupBox("Media Library")
        library_layout = QVBoxLayout(library_group)
        
        # Filter buttons
        filter_layout = QHBoxLayout()
        self.filter_all_btn = QPushButton("All")
        self.filter_image_btn = QPushButton("Images")
        self.filter_text_btn = QPushButton("Text")
        self.filter_audio_btn = QPushButton("Audio")
        self.filter_video_btn = QPushButton("Video")
        
        for btn in [self.filter_all_btn, self.filter_image_btn, 
                   self.filter_text_btn, self.filter_audio_btn, self.filter_video_btn]:
            btn.clicked.connect(self.filter_media_items)
            filter_layout.addWidget(btn)
        
        library_layout.addLayout(filter_layout)
        
        # Media list
        self.media_list = QListWidget()
        self.media_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.media_list.itemSelectionChanged.connect(self.on_selection_changed)
        library_layout.addWidget(self.media_list)
        
        layout.addWidget(library_group)
        
        # Media preview
        preview_group = QGroupBox("Preview")
        preview_layout = QVBoxLayout(preview_group)
        
        self.media_preview = MediaPreview()
        preview_layout.addWidget(self.media_preview)
        
        layout.addWidget(preview_group)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """Create the right panel with comparison and results"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # Comparison tab
        comparison_tab = self.create_comparison_tab()
        self.tab_widget.addTab(comparison_tab, "Comparison")
        
        # Results tab
        results_tab = self.create_results_tab()
        self.tab_widget.addTab(results_tab, "Results")
        
        # History tab
        history_tab = self.create_history_tab()
        self.tab_widget.addTab(history_tab, "History")
        
        return panel
    
    def create_comparison_tab(self) -> QWidget:
        """Create the comparison tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Comparison setup
        setup_group = QGroupBox("Comparison Setup")
        setup_layout = QVBoxLayout(setup_group)
        
        # Selected items display
        self.selected_items_label = QLabel("No items selected")
        setup_layout.addWidget(self.selected_items_label)
        
        # Algorithm details
        self.algorithm_details = QTextEdit()
        self.algorithm_details.setMaximumHeight(100)
        self.algorithm_details.setReadOnly(True)
        setup_layout.addWidget(self.algorithm_details)
        
        layout.addWidget(setup_group)
        
        # Comparison controls
        controls_group = QGroupBox("Controls")
        controls_layout = QHBoxLayout(controls_group)
        
        self.start_comparison_btn = QPushButton("Start Comparison")
        self.start_comparison_btn.clicked.connect(self.start_comparison)
        self.start_comparison_btn.setEnabled(False)
        controls_layout.addWidget(self.start_comparison_btn)
        
        self.cancel_comparison_btn = QPushButton("Cancel")
        self.cancel_comparison_btn.clicked.connect(self.cancel_comparison)
        self.cancel_comparison_btn.setEnabled(False)
        controls_layout.addWidget(self.cancel_comparison_btn)
        
        layout.addWidget(controls_group)
        
        # Comparison status
        self.comparison_status = QTextEdit()
        self.comparison_status.setReadOnly(True)
        layout.addWidget(self.comparison_status)
        
        return tab
    
    def create_results_tab(self) -> QWidget:
        """Create the results tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Results display
        self.comparison_results = ComparisonResults()
        layout.addWidget(self.comparison_results)
        
        return tab
    
    def create_history_tab(self) -> QWidget:
        """Create the history tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # History table
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels([
            "Date", "Source", "Target", "Algorithm", "Similarity"
        ])
        
        # Make table columns resize to content
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        layout.addWidget(self.history_table)
        
        # History controls
        history_controls = QHBoxLayout()
        
        refresh_history_btn = QPushButton("Refresh")
        refresh_history_btn.clicked.connect(self.load_comparison_history)
        history_controls.addWidget(refresh_history_btn)
        
        clear_history_btn = QPushButton("Clear History")
        clear_history_btn.clicked.connect(self.clear_history)
        history_controls.addWidget(clear_history_btn)
        
        history_controls.addStretch()
        
        layout.addLayout(history_controls)
        
        return tab
    
    def init_database(self):
        """Initialize the database"""
        try:
            init_database()
            self.status_bar.showMessage("Database initialized")
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            QMessageBox.critical(self, "Database Error", 
                               f"Failed to initialize database: {str(e)}")
    
    def setup_connections(self):
        """Setup signal connections"""
        # Update algorithm details when selection changes
        self.algorithm_combo.currentTextChanged.connect(self.update_algorithm_details)
        
        # Set up timer for periodic updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(1000)  # Update every second
    
    def upload_files(self):
        """Handle file upload"""
        file_dialog = QFileDialog()
        file_paths, _ = file_dialog.getOpenFileNames(
            self,
            "Select files to upload",
            "",
            "All supported files (*.jpg *.jpeg *.png *.bmp *.tiff *.webp *.mp4 *.avi *.mov *.mkv *.webm *.mp3 *.wav *.flac *.aac *.ogg *.txt *.md *.rtf *.doc *.docx);;All files (*.*)"
        )
        
        if file_paths:
            self.handle_files_dropped(file_paths)
    
    def handle_files_dropped(self, file_paths: List[str]):
        """Handle dropped or selected files"""
        self.status_bar.showMessage(f"Processing {len(file_paths)} files...")
        
        # TODO: Implement actual file upload to backend
        for file_path in file_paths:
            self.add_media_item_to_list(file_path)
        
        self.status_bar.showMessage(f"Added {len(file_paths)} files")
    
    def add_media_item_to_list(self, file_path: str):
        """Add a media item to the list"""
        path = Path(file_path)
        file_type = settings.get_file_type(path.name) or "unknown"
        
        item = QListWidgetItem(f"[{file_type.upper()}] {path.name}")
        item.setData(Qt.ItemDataRole.UserRole, {
            "file_path": str(path),
            "file_name": path.name,
            "file_type": file_type
        })
        
        self.media_list.addItem(item)
    
    def filter_media_items(self):
        """Filter media items by type"""
        sender = self.sender()
        filter_type = sender.text().lower()
        
        for i in range(self.media_list.count()):
            item = self.media_list.item(i)
            data = item.data(Qt.ItemDataRole.UserRole)
            
            if filter_type == "all" or data.get("file_type") == filter_type or filter_type in data.get("file_type", ""):
                item.setHidden(False)
            else:
                item.setHidden(True)
    
    def on_selection_changed(self):
        """Handle selection changes in media list"""
        selected_items = self.media_list.selectedItems()
        self.selected_items = selected_items
        
        # Update UI based on selection
        if len(selected_items) == 0:
            self.selected_items_label.setText("No items selected")
            self.compare_btn.setEnabled(False)
            self.start_comparison_btn.setEnabled(False)
            self.media_preview.clear()
        
        elif len(selected_items) == 1:
            item_data = selected_items[0].data(Qt.ItemDataRole.UserRole)
            self.selected_items_label.setText(f"Selected: {item_data['file_name']}")
            self.compare_btn.setEnabled(False)
            self.start_comparison_btn.setEnabled(False)
            self.media_preview.show_preview(item_data['file_path'], item_data['file_type'])
        
        elif len(selected_items) == 2:
            item1_data = selected_items[0].data(Qt.ItemDataRole.UserRole)
            item2_data = selected_items[1].data(Qt.ItemDataRole.UserRole)
            
            # Check if types match
            if item1_data['file_type'] == item2_data['file_type']:
                self.selected_items_label.setText(
                    f"Ready to compare: {item1_data['file_name']} vs {item2_data['file_name']}"
                )
                self.compare_btn.setEnabled(True)
                self.start_comparison_btn.setEnabled(True)
                self.media_preview.show_preview(item1_data['file_path'], item1_data['file_type'])
            else:
                self.selected_items_label.setText(
                    "Selected items must be the same type for comparison"
                )
                self.compare_btn.setEnabled(False)
                self.start_comparison_btn.setEnabled(False)
                self.media_preview.clear()
        
        else:
            self.selected_items_label.setText(f"{len(selected_items)} items selected (select 2 for comparison)")
            self.compare_btn.setEnabled(False)
            self.start_comparison_btn.setEnabled(False)
            self.media_preview.clear()
    
    def update_algorithm_details(self, algorithm_name: str):
        """Update algorithm details display"""
        details = {
            "Auto": "Automatically selects the best algorithm based on file types",
            "Fast": "Uses fast algorithms optimized for speed",
            "Comprehensive": "Uses comprehensive algorithms for detailed analysis"
        }
        
        self.algorithm_details.setText(details.get(algorithm_name, "No details available"))
    
    def start_comparison(self):
        """Start the comparison process"""
        if len(self.selected_items) != 2:
            QMessageBox.warning(self, "Selection Error", 
                              "Please select exactly 2 items for comparison")
            return
        
        # Switch to comparison tab
        self.tab_widget.setCurrentIndex(0)
        
        # Update UI for comparison in progress
        self.start_comparison_btn.setEnabled(False)
        self.cancel_comparison_btn.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        self.comparison_status.append("Starting comparison...")
        
        # TODO: Implement actual comparison logic
        # For now, simulate comparison
        self.simulate_comparison()
    
    def simulate_comparison(self):
        """Simulate comparison for demo purposes"""
        import random
        
        # Simulate progress
        for i in range(0, 101, 10):
            QTimer.singleShot(i * 50, lambda v=i: self.progress_bar.setValue(v))
        
        # Simulate completion
        QTimer.singleShot(5000, self.comparison_completed)
    
    def comparison_completed(self):
        """Handle comparison completion"""
        # Update UI
        self.start_comparison_btn.setEnabled(True)
        self.cancel_comparison_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        
        self.comparison_status.append("Comparison completed!")
        
        # Show mock results
        import random
        similarity_score = random.uniform(0.3, 0.9)
        
        # Switch to results tab
        self.tab_widget.setCurrentIndex(1)
        self.comparison_results.show_results({
            "similarity_score": similarity_score,
            "algorithm": self.algorithm_combo.currentText(),
            "details": {
                "comparison_time": "5.2 seconds",
                "method": "Mock comparison for demo"
            }
        })
        
        self.status_bar.showMessage(f"Comparison completed - Similarity: {similarity_score:.2%}")
    
    def cancel_comparison(self):
        """Cancel ongoing comparison"""
        self.start_comparison_btn.setEnabled(True)
        self.cancel_comparison_btn.setEnabled(False)
        self.progress_bar.setVisible(False)
        
        self.comparison_status.append("Comparison cancelled")
        self.status_bar.showMessage("Comparison cancelled")
    
    def load_comparison_history(self):
        """Load comparison history"""
        # TODO: Load actual history from database
        # For now, show placeholder data
        self.history_table.setRowCount(0)
        
        # Add some mock history data
        mock_data = [
            ["2024-01-15 10:30", "image1.jpg", "image2.jpg", "SSIM", "0.85"],
            ["2024-01-15 10:25", "text1.txt", "text2.txt", "Levenshtein", "0.72"],
            ["2024-01-15 10:20", "audio1.mp3", "audio2.mp3", "MFCC", "0.63"]
        ]
        
        for row_data in mock_data:
            row = self.history_table.rowCount()
            self.history_table.insertRow(row)
            for col, data in enumerate(row_data):
                self.history_table.setItem(row, col, QTableWidgetItem(data))
    
    def clear_history(self):
        """Clear comparison history"""
        reply = QMessageBox.question(
            self, "Clear History", 
            "Are you sure you want to clear all comparison history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.history_table.setRowCount(0)
            self.status_bar.showMessage("History cleared")
    
    def update_ui(self):
        """Periodic UI updates"""
        # Update media count in status bar
        media_count = self.media_list.count()
        if media_count > 0:
            visible_count = sum(1 for i in range(media_count) 
                              if not self.media_list.item(i).isHidden())
            if media_count != visible_count:
                self.status_bar.showMessage(f"{visible_count}/{media_count} media items")
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About Multimodal Comparator",
            f"""{settings.app_name} v{settings.app_version}
            \nA powerful tool for comparing images, audio, video, and text files 
using advanced machine learning algorithms.
            \nFeatures:
• Multi-format support
• Advanced ML algorithms
• Intuitive drag-and-drop interface
• Comprehensive analysis and reporting
            \nDeveloped with PyQt6 and FastAPI"""
        )
    
    def closeEvent(self, event):
        """Handle application close event"""
        reply = QMessageBox.question(
            self, "Exit Application",
            "Are you sure you want to exit?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName(settings.app_name)
    app.setApplicationVersion(settings.app_version)
    app.setOrganizationName("Multimodal Analytics")
    
    # Create and show main window
    window = MultimodalComparatorApp()
    window.show()
    
    # Load initial data
    window.load_comparison_history()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
