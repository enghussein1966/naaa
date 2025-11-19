"""
Modern Comparison Results Widget
عنصر نتائج المقارنة الحديث

Enhanced comparison results widget that integrates with the new modern architecture
while maintaining compatibility with existing PyQt6 interface.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                           QPushButton, QTextEdit, QProgressBar, QGroupBox,
                           QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import Dict, Any, Optional, List
import asyncio
import logging

# Import new architecture components
try:
    from ..core.component_manager import BaseComponent, ComponentMetadata, ComponentType
    from ..core.ui_components import ComparisonResultCard
    MODERN_ARCH_AVAILABLE = True
except ImportError:
    MODERN_ARCH_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Modern architecture components not available, using legacy mode")

class ComparisonResults(QWidget):
    """Enhanced widget for displaying comparison results with modern architecture integration"""
    
    # PyQt signals for modern architecture integration
    results_updated = pyqtSignal(dict)
    export_requested = pyqtSignal()
    report_requested = pyqtSignal()
    
    def __init__(self, parent=None, enable_modern_integration=True):
        super().__init__(parent)
        self.current_results: Optional[Dict[str, Any]] = None
        self.enable_modern_integration = enable_modern_integration and MODERN_ARCH_AVAILABLE
        
        # Modern architecture components
        self.modern_card: Optional[ComparisonResultCard] = None
        self.component_bridge: Optional['ModernComponentBridge'] = None
        
        self.setup_ui()
        
        if self.enable_modern_integration:
            self._setup_modern_integration()
    
    def setup_ui(self):
        """Setup the user interface"""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Results header
        header_group = QGroupBox("Comparison Results")
        header_layout = QVBoxLayout(header_group)
        
        # Similarity score display
        self.score_layout = QHBoxLayout()
        
        self.score_label = QLabel("Similarity Score:")
        self.score_layout.addWidget(self.score_label)
        
        self.score_value = QLabel("--")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        self.score_value.setFont(font)
        self.score_layout.addWidget(self.score_value)
        
        self.score_layout.addStretch()
        
        # Algorithm info
        self.algorithm_label = QLabel("Algorithm: --")
        self.score_layout.addWidget(self.algorithm_label)
        
        header_layout.addLayout(self.score_layout)
        
        # Progress bar for similarity
        self.similarity_progress = QProgressBar()
        self.similarity_progress.setMinimum(0)
        self.similarity_progress.setMaximum(100)
        self.similarity_progress.setValue(0)
        self.similarity_progress.setTextVisible(True)
        header_layout.addWidget(self.similarity_progress)
        
        layout.addWidget(header_group)
        
        # Detailed results
        details_group = QGroupBox("Detailed Results")
        details_layout = QVBoxLayout(details_group)
        
        # Results table
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(2)
        self.results_table.setHorizontalHeaderLabels(["Metric", "Value"])
        
        # Make table columns resize to content
        header = self.results_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        
        details_layout.addWidget(self.results_table)
        
        layout.addWidget(details_group)
        
        # Raw results
        raw_group = QGroupBox("Raw Output")
        raw_layout = QVBoxLayout(raw_group)
        
        self.raw_results = QTextEdit()
        self.raw_results.setReadOnly(True)
        self.raw_results.setMaximumHeight(150)
        raw_layout.addWidget(self.raw_results)
        
        layout.addWidget(raw_group)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.export_button = QPushButton("Export Results")
        self.export_button.clicked.connect(self.export_results)
        self.export_button.setEnabled(False)
        button_layout.addWidget(self.export_button)
        
        self.save_report_button = QPushButton("Generate Report")
        self.save_report_button.clicked.connect(self.generate_report)
        self.save_report_button.setEnabled(False)
        button_layout.addWidget(self.save_report_button)
        
        button_layout.addStretch()
        
        self.clear_button = QPushButton("Clear Results")
        self.clear_button.clicked.connect(self.clear_results)
        button_layout.addWidget(self.clear_button)
        
        layout.addLayout(button_layout)
        
        # Initially show no results message
        self.show_no_results()
    
    def _setup_modern_integration(self):
        """Setup integration with modern architecture"""
        try:
            if MODERN_ARCH_AVAILABLE:
                self.component_bridge = ModernComponentBridge(self)
                
                # Connect signals for data synchronization
                self.results_updated.connect(self.component_bridge.update_modern_component)
                
                logger.info("Modern architecture integration enabled for ComparisonResults")
        except Exception as e:
            logger.error(f"Failed to setup modern integration: {e}")
            self.enable_modern_integration = False
    
    def show_results(self, results: Dict[str, Any]):
        """Display comparison results"""
        self.current_results = results
        
        # Update similarity score
        similarity_score = results.get("similarity_score", 0.0)
        self.score_value.setText(f"{similarity_score:.2%}")
        
        # Update progress bar
        progress_value = int(similarity_score * 100)
        self.similarity_progress.setValue(progress_value)
        
        # Color code the progress bar
        if similarity_score >= 0.8:
            color = "#4CAF50"  # Green
        elif similarity_score >= 0.6:
            color = "#FF9800"  # Orange
        elif similarity_score >= 0.4:
            color = "#FFC107"  # Yellow
        else:
            color = "#F44336"  # Red
        
        self.similarity_progress.setStyleSheet(f"""
            QProgressBar::chunk {{
                background-color: {color};
            }}
        """)
        
        # Update algorithm info
        algorithm = results.get("algorithm", "Unknown")
        self.algorithm_label.setText(f"Algorithm: {algorithm}")
        
        # Update results table
        self._populate_results_table(results)
        
        # Update raw results
        import json
        self.raw_results.setPlainText(
            json.dumps(results, indent=2, ensure_ascii=False)
        )
        
        # Enable action buttons
        self.export_button.setEnabled(True)
        self.save_report_button.setEnabled(True)
        
        # Emit signal for modern architecture integration
        if self.enable_modern_integration:
            self.results_updated.emit(results)
    
    def _populate_results_table(self, results: Dict[str, Any]):
        """Populate the results table with metrics"""
        # Clear existing rows
        self.results_table.setRowCount(0)
        
        # Basic metrics
        metrics = [
            ("Similarity Score", f"{results.get('similarity_score', 0.0):.4f}"),
            ("Algorithm", results.get("algorithm", "Unknown")),
        ]
        
        # Add detailed metrics if available
        details = results.get("details", {})
        if details:
            for key, value in details.items():
                if isinstance(value, (int, float)):
                    metrics.append((key.replace("_", " ").title(), f"{value:.4f}" if isinstance(value, float) else str(value)))
                else:
                    metrics.append((key.replace("_", " ").title(), str(value)))
        
        # Add metrics specific to different algorithms
        if "hash_difference" in results:
            metrics.append(("Hash Difference", str(results["hash_difference"])))
        
        if "distance" in results:
            metrics.append(("Edit Distance", str(results["distance"])))
        
        if "intersection_size" in results:
            metrics.append(("Common Words", str(results["intersection_size"])))
        
        if "union_size" in results:
            metrics.append(("Total Unique Words", str(results["union_size"])))
        
        # Populate table
        for i, (metric, value) in enumerate(metrics):
            self.results_table.insertRow(i)
            self.results_table.setItem(i, 0, QTableWidgetItem(metric))
            self.results_table.setItem(i, 1, QTableWidgetItem(value))
    
    def show_no_results(self):
        """Show message when no results are available"""
        self.score_value.setText("--")
        self.algorithm_label.setText("Algorithm: --")
        self.similarity_progress.setValue(0)
        self.similarity_progress.setStyleSheet("")
        self.results_table.setRowCount(0)
        self.raw_results.setPlainText("No comparison results available")
        
        # Disable action buttons
        self.export_button.setEnabled(False)
        self.save_report_button.setEnabled(False)
    
    def export_results(self):
        """Export results to file"""
        if not hasattr(self, 'current_results'):
            return
        
        from PyQt6.QtWidgets import QFileDialog, QMessageBox
        import json
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Results",
            "comparison_results.json",
            "JSON files (*.json);;CSV files (*.csv);;All files (*.*)"
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(self.current_results, f, indent=2, ensure_ascii=False)
                elif file_path.endswith('.csv'):
                    import csv
                    with open(file_path, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow(['Metric', 'Value'])
                        
                        # Write basic metrics
                        writer.writerow(['Similarity Score', self.current_results.get('similarity_score', 0.0)])
                        writer.writerow(['Algorithm', self.current_results.get('algorithm', 'Unknown')])
                        
                        # Write details
                        details = self.current_results.get('details', {})
                        for key, value in details.items():
                            writer.writerow([key.replace('_', ' ').title(), value])
                
                QMessageBox.information(self, "Export Successful", f"Results exported to {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export results: {str(e)}")
    
    def generate_report(self):
        """Generate detailed report"""
        if not hasattr(self, 'current_results'):
            return
        
        from PyQt6.QtWidgets import QMessageBox
        
        # TODO: Implement report generation
        QMessageBox.information(
            self, 
            "Report Generation", 
            "Report generation will be implemented in the next version."
        )
    
    def clear_results(self):
        """Clear all results"""
        self.show_no_results()
        if hasattr(self, 'current_results'):
            delattr(self, 'current_results')
        
        # Notify modern architecture integration
        if self.enable_modern_integration:
            self.results_updated.emit({})
    
    def get_modern_component(self) -> Optional['ComparisonResultCard']:
        """Get the modern architecture component for this widget"""
        if hasattr(self, 'component_bridge') and self.component_bridge:
            return self.component_bridge.modern_component
        return None


if MODERN_ARCH_AVAILABLE:
    class ModernComponentBridge:
        """Bridge between PyQt6 widget and modern architecture component"""
        
        def __init__(self, qt_widget: ComparisonResults):
            self.qt_widget = qt_widget
            self.modern_component: Optional[ComparisonResultCard] = None
            self.component_manager = None
            self._setup_modern_component()
        
        def _setup_modern_component(self):
            """Setup the modern architecture component"""
            try:
                # Create component metadata
                metadata = ComponentMetadata(
                    name="ComparisonResultCard",
                    type=ComponentType.WIDGET,
                    description="Modern comparison result card integrated with PyQt6",
                    version="1.0.0",
                    capabilities=["comparison", "visualization", "interactive", "qt_integration"]
                )
                
                # Create standalone component for bridge
                self.modern_component = ComparisonResultCard(f"qt_bridge_{id(self.qt_widget)}")
                self.modern_component.metadata = metadata
                
                # Initialize the component asynchronously
                asyncio.create_task(self.modern_component.initialize())
                
                logging.getLogger(__name__).info("Modern component bridge initialized")
                
            except Exception as e:
                logging.getLogger(__name__).error(f"Failed to setup modern component: {e}")
        
        def update_modern_component(self, results: Dict[str, Any]):
            """Update modern component with new results"""
            if self.modern_component:
                try:
                    # Update the modern component asynchronously
                    asyncio.create_task(
                        self.modern_component.update_comparison_data(results)
                    )
                except Exception as e:
                    logging.getLogger(__name__).error(f"Failed to update modern component: {e}")
        
        async def sync_to_modern(self):
            """Sync PyQt6 widget state to modern component"""
            if self.modern_component and hasattr(self.qt_widget, 'current_results') and self.qt_widget.current_results:
                await self.modern_component.update_comparison_data(
                    self.qt_widget.current_results
                )
        
        async def sync_from_modern(self):
            """Sync modern component state to PyQt6 widget"""
            if self.modern_component:
                # Get modern component state and update PyQt6 widget
                modern_render = await self.modern_component.render()
                if modern_render and "comparison_data" in modern_render:
                    self.qt_widget.show_results(modern_render["comparison_data"])
else:
    # Fallback when modern architecture is not available
    class ModernComponentBridge:
        def __init__(self, qt_widget):
            self.qt_widget = qt_widget
            self.modern_component = None
        
        def update_modern_component(self, results):
            pass
        
        async def sync_to_modern(self):
            pass
        
        async def sync_from_modern(self):
            pass
