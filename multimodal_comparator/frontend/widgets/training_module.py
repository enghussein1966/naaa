"""
Training Module widget for adding new samples and expanding the knowledge base
"""

import os
import asyncio
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTextEdit, QTreeWidget, QTreeWidgetItem, QProgressBar,
    QGroupBox, QGridLayout, QComboBox, QSpinBox, QCheckBox,
    QFileDialog, QMessageBox, QTabWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, QMutex
from PyQt6.QtGui import QFont, QPixmap

class TrainingWorker(QThread):
    """Worker thread for training operations"""
    
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    training_completed = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, file_paths: List[str], training_config: Dict[str, Any]):
        super().__init__()
        self.file_paths = file_paths
        self.training_config = training_config
        self.is_cancelled = False
        
    def run(self):
        """Run the training process"""
        try:
            total_files = len(self.file_paths)
            successful_files = []
            failed_files = []
            
            for i, file_path in enumerate(self.file_paths):
                if self.is_cancelled:
                    break
                    
                self.status_updated.emit(f"Processing {Path(file_path).name}...")
                
                # Simulate processing (replace with actual training logic)
                success = self.process_file(file_path)
                
                if success:
                    successful_files.append(file_path)
                else:
                    failed_files.append(file_path)
                
                progress = int((i + 1) / total_files * 100)
                self.progress_updated.emit(progress)
                
                # Simulate processing time
                self.msleep(100)
            
            if not self.is_cancelled:
                results = {
                    "total_files": total_files,
                    "successful": len(successful_files),
                    "failed": len(failed_files),
                    "successful_files": successful_files,
                    "failed_files": failed_files
                }
                self.training_completed.emit(results)
                
        except Exception as e:
            self.error_occurred.emit(str(e))
    
    def process_file(self, file_path: str) -> bool:
        """Process a single file (placeholder for actual implementation)"""
        try:
            # TODO: Implement actual training logic
            # 1. Load and validate file
            # 2. Extract embeddings
            # 3. Store in database
            # 4. Update training session
            
            # For now, just check if file exists and has valid extension
            path = Path(file_path)
            if not path.exists():
                return False
                
            valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.mp4', '.avi', '.mp3', '.wav', '.txt', '.md'}
            return path.suffix.lower() in valid_extensions
            
        except Exception:
            return False
    
    def cancel(self):
        """Cancel the training process"""
        self.is_cancelled = True

class TrainingModuleWidget(QWidget):
    """Main training module widget"""
    
    training_started = pyqtSignal()
    training_completed = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.training_worker = None
        self.current_files = []
        self.training_sessions = []
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        layout = QVBoxLayout(self)
        
        # Title
        title_frame = QFrame()
        title_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        title_layout = QHBoxLayout(title_frame)
        
        title_label = QLabel("Training Module")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_layout.addWidget(title_label)
        
        title_layout.addStretch()
        
        # Status label
        self.status_label = QLabel("Ready to train")
        self.status_label.setStyleSheet("color: #666;")
        title_layout.addWidget(self.status_label)
        
        layout.addWidget(title_frame)
        
        # Create tabs for different training aspects
        tab_widget = QTabWidget()
        
        # File Upload Tab
        self.create_upload_tab(tab_widget)
        
        # Configuration Tab
        self.create_config_tab(tab_widget)
        
        # Training History Tab
        self.create_history_tab(tab_widget)
        
        layout.addWidget(tab_widget)\n        \n        # Progress section\n        self.create_progress_section(layout)\n        \n    def create_upload_tab(self, parent_tab_widget):\n        \"\"\"Create the file upload tab\"\"\"\n        upload_widget = QWidget()\n        layout = QVBoxLayout(upload_widget)\n        \n        # File selection section\n        file_group = QGroupBox(\"Select Training Files\")\n        file_layout = QVBoxLayout(file_group)\n        \n        # Buttons\n        button_layout = QHBoxLayout()\n        \n        self.add_files_btn = QPushButton(\"Add Files\")\n        self.add_files_btn.clicked.connect(self.add_files)\n        button_layout.addWidget(self.add_files_btn)\n        \n        self.add_folder_btn = QPushButton(\"Add Folder\")\n        self.add_folder_btn.clicked.connect(self.add_folder)\n        button_layout.addWidget(self.add_folder_btn)\n        \n        self.clear_files_btn = QPushButton(\"Clear All\")\n        self.clear_files_btn.clicked.connect(self.clear_files)\n        button_layout.addWidget(self.clear_files_btn)\n        \n        button_layout.addStretch()\n        file_layout.addLayout(button_layout)\n        \n        # File list\n        self.file_tree = QTreeWidget()\n        self.file_tree.setHeaderLabels([\"File Name\", \"Type\", \"Size\", \"Status\"])\n        file_layout.addWidget(self.file_tree)\n        \n        # File stats\n        stats_layout = QHBoxLayout()\n        self.file_count_label = QLabel(\"Files: 0\")\n        self.total_size_label = QLabel(\"Total Size: 0 MB\")\n        stats_layout.addWidget(self.file_count_label)\n        stats_layout.addWidget(self.total_size_label)\n        stats_layout.addStretch()\n        file_layout.addLayout(stats_layout)\n        \n        layout.addWidget(file_group)\n        \n        # Training controls\n        control_group = QGroupBox(\"Training Controls\")\n        control_layout = QHBoxLayout(control_group)\n        \n        self.start_training_btn = QPushButton(\"Start Training\")\n        self.start_training_btn.setEnabled(False)\n        self.start_training_btn.clicked.connect(self.start_training)\n        control_layout.addWidget(self.start_training_btn)\n        \n        self.cancel_training_btn = QPushButton(\"Cancel Training\")\n        self.cancel_training_btn.setEnabled(False)\n        self.cancel_training_btn.clicked.connect(self.cancel_training)\n        control_layout.addWidget(self.cancel_training_btn)\n        \n        control_layout.addStretch()\n        \n        layout.addWidget(control_group)\n        \n        parent_tab_widget.addTab(upload_widget, \"File Upload\")\n        \n    def create_config_tab(self, parent_tab_widget):\n        \"\"\"Create the configuration tab\"\"\"\n        config_widget = QWidget()\n        layout = QVBoxLayout(config_widget)\n        \n        # Embedding configuration\n        embedding_group = QGroupBox(\"Embedding Configuration\")\n        embedding_layout = QGridLayout(embedding_group)\n        \n        # Model selections\n        embedding_layout.addWidget(QLabel(\"Image Model:\"), 0, 0)\n        self.image_model_combo = QComboBox()\n        self.image_model_combo.addItems([\"CLIP ViT-B/32\", \"CLIP ViT-L/14\", \"EfficientNet-B0\"])\n        embedding_layout.addWidget(self.image_model_combo, 0, 1)\n        \n        embedding_layout.addWidget(QLabel(\"Text Model:\"), 1, 0)\n        self.text_model_combo = QComboBox()\n        self.text_model_combo.addItems([\"all-MiniLM-L6-v2\", \"all-mpnet-base-v2\", \"sentence-t5-base\"])\n        embedding_layout.addWidget(self.text_model_combo, 1, 1)\n        \n        embedding_layout.addWidget(QLabel(\"Audio Features:\"), 2, 0)\n        self.audio_features_combo = QComboBox()\n        self.audio_features_combo.addItems([\"MFCC + Chroma\", \"MFCC Only\", \"Chroma Only\", \"Mel Spectrogram\"])\n        embedding_layout.addWidget(self.audio_features_combo, 2, 1)\n        \n        # Processing options\n        embedding_layout.addWidget(QLabel(\"Batch Size:\"), 3, 0)\n        self.batch_size_spin = QSpinBox()\n        self.batch_size_spin.setRange(1, 100)\n        self.batch_size_spin.setValue(16)\n        embedding_layout.addWidget(self.batch_size_spin, 3, 1)\n        \n        # Advanced options\n        self.cache_embeddings_check = QCheckBox(\"Cache embeddings for faster retrieval\")\n        self.cache_embeddings_check.setChecked(True)\n        embedding_layout.addWidget(self.cache_embeddings_check, 4, 0, 1, 2)\n        \n        self.extract_metadata_check = QCheckBox(\"Extract detailed metadata\")\n        self.extract_metadata_check.setChecked(True)\n        embedding_layout.addWidget(self.extract_metadata_check, 5, 0, 1, 2)\n        \n        layout.addWidget(embedding_group)\n        \n        # Database configuration\n        db_group = QGroupBox(\"Database Configuration\")\n        db_layout = QGridLayout(db_group)\n        \n        db_layout.addWidget(QLabel(\"Auto-backup:\"), 0, 0)\n        self.auto_backup_check = QCheckBox(\"Create backup before training\")\n        self.auto_backup_check.setChecked(True)\n        db_layout.addWidget(self.auto_backup_check, 0, 1)\n        \n        db_layout.addWidget(QLabel(\"Duplicate Detection:\"), 1, 0)\n        self.duplicate_detection_check = QCheckBox(\"Skip duplicate files\")\n        self.duplicate_detection_check.setChecked(True)\n        db_layout.addWidget(self.duplicate_detection_check, 1, 1)\n        \n        layout.addWidget(db_group)\n        \n        layout.addStretch()\n        \n        parent_tab_widget.addTab(config_widget, \"Configuration\")\n        \n    def create_history_tab(self, parent_tab_widget):\n        \"\"\"Create the training history tab\"\"\"\n        history_widget = QWidget()\n        layout = QVBoxLayout(history_widget)\n        \n        # Controls\n        controls_layout = QHBoxLayout()\n        \n        refresh_btn = QPushButton(\"Refresh\")\n        refresh_btn.clicked.connect(self.refresh_history)\n        controls_layout.addWidget(refresh_btn)\n        \n        export_history_btn = QPushButton(\"Export History\")\n        export_history_btn.clicked.connect(self.export_history)\n        controls_layout.addWidget(export_history_btn)\n        \n        controls_layout.addStretch()\n        \n        layout.addLayout(controls_layout)\n        \n        # History table\n        self.history_table = QTableWidget()\n        self.history_table.setColumnCount(6)\n        self.history_table.setHorizontalHeaderLabels([\n            \"Date\", \"Files Added\", \"Success Rate\", \"Duration\", \"Model Used\", \"Status\"\n        ])\n        \n        # Make table headers resize to content\n        header = self.history_table.horizontalHeader()\n        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)\n        \n        layout.addWidget(self.history_table)\n        \n        parent_tab_widget.addTab(history_widget, \"Training History\")\n        \n    def create_progress_section(self, parent_layout):\n        \"\"\"Create the progress section\"\"\"\n        progress_group = QGroupBox(\"Training Progress\")\n        progress_layout = QVBoxLayout(progress_group)\n        \n        # Progress bar\n        self.progress_bar = QProgressBar()\n        self.progress_bar.setVisible(False)\n        progress_layout.addWidget(self.progress_bar)\n        \n        # Status text\n        self.progress_text = QTextEdit()\n        self.progress_text.setMaximumHeight(100)\n        self.progress_text.setReadOnly(True)\n        progress_layout.addWidget(self.progress_text)\n        \n        parent_layout.addWidget(progress_group)\n        \n    def add_files(self):\n        \"\"\"Add individual files\"\"\"\n        file_dialog = QFileDialog()\n        file_paths, _ = file_dialog.getOpenFileNames(\n            self,\n            \"Select Training Files\",\n            \"\",\n            \"All Supported (*.jpg *.jpeg *.png *.bmp *.mp4 *.avi *.mp3 *.wav *.txt *.md);;\"\n            \"Images (*.jpg *.jpeg *.png *.bmp);;\"\n            \"Videos (*.mp4 *.avi *.mov *.mkv);;\"\n            \"Audio (*.mp3 *.wav *.flac *.aac);;\"\n            \"Text (*.txt *.md *.rtf);;\"\n            \"All Files (*.*)\"\n        )\n        \n        if file_paths:\n            self.add_files_to_list(file_paths)\n            \n    def add_folder(self):\n        \"\"\"Add all files from a folder\"\"\"\n        folder_dialog = QFileDialog()\n        folder_path = folder_dialog.getExistingDirectory(self, \"Select Training Folder\")\n        \n        if folder_path:\n            # Find all supported files in folder\n            supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.mp4', '.avi', '.mp3', '.wav', '.txt', '.md'}\n            file_paths = []\n            \n            for file_path in Path(folder_path).rglob('*'):\n                if file_path.is_file() and file_path.suffix.lower() in supported_extensions:\n                    file_paths.append(str(file_path))\n            \n            if file_paths:\n                self.add_files_to_list(file_paths)\n            else:\n                QMessageBox.information(self, \"No Files\", \"No supported files found in the selected folder.\")\n                \n    def add_files_to_list(self, file_paths: List[str]):\n        \"\"\"Add files to the training list\"\"\"\n        for file_path in file_paths:\n            if file_path not in self.current_files:\n                self.current_files.append(file_path)\n                \n                # Add to tree widget\n                path = Path(file_path)\n                file_type = self.get_file_type(path.suffix)\n                file_size = f\"{path.stat().st_size / (1024*1024):.2f} MB\"\n                \n                item = QTreeWidgetItem([\n                    path.name,\n                    file_type,\n                    file_size,\n                    \"Ready\"\n                ])\n                self.file_tree.addTopLevelItem(item)\n        \n        self.update_file_stats()\n        \n    def get_file_type(self, extension: str) -> str:\n        \"\"\"Get file type from extension\"\"\"\n        extension = extension.lower()\n        if extension in {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}:\n            return \"Image\"\n        elif extension in {'.mp4', '.avi', '.mov', '.mkv', '.webm'}:\n            return \"Video\"\n        elif extension in {'.mp3', '.wav', '.flac', '.aac', '.ogg'}:\n            return \"Audio\"\n        elif extension in {'.txt', '.md', '.rtf', '.doc', '.docx'}:\n            return \"Text\"\n        else:\n            return \"Unknown\"\n            \n    def clear_files(self):\n        \"\"\"Clear all files from the list\"\"\"\n        self.current_files.clear()\n        self.file_tree.clear()\n        self.update_file_stats()\n        \n    def update_file_stats(self):\n        \"\"\"Update file statistics\"\"\"\n        total_files = len(self.current_files)\n        total_size = 0\n        \n        for file_path in self.current_files:\n            try:\n                total_size += Path(file_path).stat().st_size\n            except:\n                pass\n        \n        total_size_mb = total_size / (1024 * 1024)\n        \n        self.file_count_label.setText(f\"Files: {total_files}\")\n        self.total_size_label.setText(f\"Total Size: {total_size_mb:.2f} MB\")\n        \n        # Enable/disable training button\n        self.start_training_btn.setEnabled(total_files > 0)\n        \n    def start_training(self):\n        \"\"\"Start the training process\"\"\"\n        if not self.current_files:\n            QMessageBox.warning(self, \"No Files\", \"Please add files to train on.\")\n            return\n            \n        # Get training configuration\n        config = {\n            \"image_model\": self.image_model_combo.currentText(),\n            \"text_model\": self.text_model_combo.currentText(),\n            \"audio_features\": self.audio_features_combo.currentText(),\n            \"batch_size\": self.batch_size_spin.value(),\n            \"cache_embeddings\": self.cache_embeddings_check.isChecked(),\n            \"extract_metadata\": self.extract_metadata_check.isChecked(),\n            \"auto_backup\": self.auto_backup_check.isChecked(),\n            \"duplicate_detection\": self.duplicate_detection_check.isChecked()\n        }\n        \n        # Start training worker\n        self.training_worker = TrainingWorker(self.current_files.copy(), config)\n        self.training_worker.progress_updated.connect(self.update_progress)\n        self.training_worker.status_updated.connect(self.update_status)\n        self.training_worker.training_completed.connect(self.training_finished)\n        self.training_worker.error_occurred.connect(self.training_error)\n        \n        self.training_worker.start()\n        \n        # Update UI state\n        self.start_training_btn.setEnabled(False)\n        self.cancel_training_btn.setEnabled(True)\n        self.progress_bar.setVisible(True)\n        self.progress_bar.setValue(0)\n        \n        self.progress_text.clear()\n        self.progress_text.append(f\"Training started with {len(self.current_files)} files...\")\n        \n        self.training_started.emit()\n        \n    def cancel_training(self):\n        \"\"\"Cancel the training process\"\"\"\n        if self.training_worker and self.training_worker.isRunning():\n            self.training_worker.cancel()\n            self.training_worker.wait()\n            \n        self.training_cancelled()\n        \n    def update_progress(self, value: int):\n        \"\"\"Update progress bar\"\"\"\n        self.progress_bar.setValue(value)\n        \n    def update_status(self, status: str):\n        \"\"\"Update status text\"\"\"\n        self.status_label.setText(status)\n        self.progress_text.append(status)\n        \n    def training_finished(self, results: Dict[str, Any]):\n        \"\"\"Handle training completion\"\"\"\n        self.progress_bar.setValue(100)\n        self.status_label.setText(\"Training completed\")\n        \n        # Show results\n        success_rate = (results[\"successful\"] / results[\"total_files\"]) * 100\n        \n        result_text = f\"\"\"\nTraining Completed!\n\nResults:\n- Total files: {results[\"total_files\"]}\n- Successfully processed: {results[\"successful\"]}\n- Failed: {results[\"failed\"]}\n- Success rate: {success_rate:.1f}%\n\"\"\"\n        \n        self.progress_text.append(result_text)\n        \n        if results[\"failed\"] > 0:\n            self.progress_text.append(\"\\nFailed files:\")\n            for failed_file in results[\"failed_files\"]:\n                self.progress_text.append(f\"- {Path(failed_file).name}\")\n        \n        # Update file tree status\n        for i in range(self.file_tree.topLevelItemCount()):\n            item = self.file_tree.topLevelItem(i)\n            file_name = item.text(0)\n            \n            # Find corresponding file in results\n            file_found = False\n            for success_file in results[\"successful_files\"]:\n                if Path(success_file).name == file_name:\n                    item.setText(3, \"Success\")\n                    file_found = True\n                    break\n            \n            if not file_found:\n                item.setText(3, \"Failed\")\n        \n        # Add to training history\n        self.add_training_session(results)\n        \n        # Reset UI state\n        self.reset_training_ui()\n        \n        # Emit completion signal\n        self.training_completed.emit(results)\n        \n        # Show completion message\n        QMessageBox.information(\n            self, \n            \"Training Complete\", \n            f\"Training completed successfully!\\n\\n\"\n            f\"Processed: {results['successful']}/{results['total_files']} files\\n\"\n            f\"Success rate: {success_rate:.1f}%\"\n        )\n        \n    def training_error(self, error_message: str):\n        \"\"\"Handle training error\"\"\"\n        self.status_label.setText(\"Training failed\")\n        self.progress_text.append(f\"Error: {error_message}\")\n        \n        self.reset_training_ui()\n        \n        QMessageBox.critical(self, \"Training Error\", f\"Training failed with error:\\n{error_message}\")\n        \n    def training_cancelled(self):\n        \"\"\"Handle training cancellation\"\"\"\n        self.status_label.setText(\"Training cancelled\")\n        self.progress_text.append(\"Training cancelled by user.\")\n        \n        self.reset_training_ui()\n        \n    def reset_training_ui(self):\n        \"\"\"Reset UI to pre-training state\"\"\"\n        self.start_training_btn.setEnabled(len(self.current_files) > 0)\n        self.cancel_training_btn.setEnabled(False)\n        self.progress_bar.setVisible(False)\n        \n    def add_training_session(self, results: Dict[str, Any]):\n        \"\"\"Add training session to history\"\"\"\n        session = {\n            \"date\": datetime.now(),\n            \"files_added\": results[\"total_files\"],\n            \"successful\": results[\"successful\"],\n            \"failed\": results[\"failed\"],\n            \"duration\": \"N/A\",  # TODO: Track actual duration\n            \"model_used\": self.image_model_combo.currentText(),\n            \"status\": \"Completed\"\n        }\n        \n        self.training_sessions.append(session)\n        self.refresh_history()\n        \n    def refresh_history(self):\n        \"\"\"Refresh training history display\"\"\"\n        self.history_table.setRowCount(len(self.training_sessions))\n        \n        for i, session in enumerate(self.training_sessions):\n            success_rate = (session[\"successful\"] / session[\"files_added\"]) * 100 if session[\"files_added\"] > 0 else 0\n            \n            self.history_table.setItem(i, 0, QTableWidgetItem(session[\"date\"].strftime(\"%Y-%m-%d %H:%M\")))\n            self.history_table.setItem(i, 1, QTableWidgetItem(str(session[\"files_added\"])))\n            self.history_table.setItem(i, 2, QTableWidgetItem(f\"{success_rate:.1f}%\"))\n            self.history_table.setItem(i, 3, QTableWidgetItem(session[\"duration\"]))\n            self.history_table.setItem(i, 4, QTableWidgetItem(session[\"model_used\"]))\n            self.history_table.setItem(i, 5, QTableWidgetItem(session[\"status\"]))\n            \n    def export_history(self):\n        \"\"\"Export training history to CSV\"\"\"\n        if not self.training_sessions:\n            QMessageBox.information(self, \"No Data\", \"No training history to export.\")\n            return\n            \n        file_dialog = QFileDialog()\n        file_path, _ = file_dialog.getSaveFileName(\n            self, \"Export Training History\", \"training_history.csv\", \"CSV Files (*.csv)\"\n        )\n        \n        if file_path:\n            try:\n                import csv\n                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:\n                    writer = csv.writer(csvfile)\n                    \n                    # Write header\n                    writer.writerow([\"Date\", \"Files Added\", \"Successful\", \"Failed\", \"Success Rate\", \"Duration\", \"Model Used\", \"Status\"])\n                    \n                    # Write data\n                    for session in self.training_sessions:\n                        success_rate = (session[\"successful\"] / session[\"files_added\"]) * 100 if session[\"files_added\"] > 0 else 0\n                        writer.writerow([\n                            session[\"date\"].strftime(\"%Y-%m-%d %H:%M:%S\"),\n                            session[\"files_added\"],\n                            session[\"successful\"],\n                            session[\"failed\"],\n                            f\"{success_rate:.1f}%\",\n                            session[\"duration\"],\n                            session[\"model_used\"],\n                            session[\"status\"]\n                        ])\n                \n                QMessageBox.information(self, \"Export Successful\", f\"Training history exported to:\\n{file_path}\")\n                \n            except Exception as e:\n                QMessageBox.critical(self, \"Export Error\", f\"Failed to export history:\\n{str(e)}\")\n