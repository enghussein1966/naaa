"""
Main Frontend Application Integration
تطبيق واجهة المستخدم الرئيسي المتكامل

Integrates the modern architecture with existing PyQt6 components
for a seamless user experience.
"""

import asyncio
import sys
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt6.QtCore import QTimer, pyqtSignal

# Import modern architecture
try:
    from .core.application import MultimodalComparatorApp, AppConfig, AppState
    from .core.component_manager import ComponentManager
    from .core.layout_manager import LayoutManager
    from .gui.main_window import MainWindow
    from .widgets.comparison_results import ComparisonResults
    MODERN_ARCH_AVAILABLE = True
except ImportError as e:
    print(f"Modern architecture not available: {e}")
    MODERN_ARCH_AVAILABLE = False
    from .gui.main_window import MainWindow

logger = logging.getLogger(__name__)

class HybridApplication(QMainWindow):
    """Hybrid application that integrates modern architecture with PyQt6"""
    
    # Signals
    state_changed = pyqtSignal(str)
    component_updated = pyqtSignal(str, dict)
    
    def __init__(self):
        super().__init__()
        
        # Application state
        self.app_state = "initializing"
        self.modern_app: Optional[MultimodalComparatorApp] = None
        self.main_window_widget: Optional[MainWindow] = None
        
        # Integration components
        self.modern_components: Dict[str, Any] = {}
        self.qt_components: Dict[str, QWidget] = {}
        
        # Event loop integration
        self.async_timer = QTimer()
        self.async_timer.timeout.connect(self._process_async_events)
        self.async_timer.start(50)  # Process async events every 50ms
        
        self.setup_ui()
        
        if MODERN_ARCH_AVAILABLE:
            self.setup_modern_integration()
    
    def setup_ui(self):
        """Setup the main UI"""
        self.setWindowTitle("Multimodal Comparator - Hybrid Architecture")
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout(central_widget)
        
        # Create main window widget
        self.main_window_widget = MainWindow()
        layout.addWidget(self.main_window_widget)
        
        # Register PyQt6 components
        self.qt_components["main_window"] = self.main_window_widget
        
        # Connect signals
        if hasattr(self.main_window_widget, 'comparison_completed'):
            self.main_window_widget.comparison_completed.connect(self._on_comparison_completed)
    
    def setup_modern_integration(self):
        """Setup modern architecture integration"""
        try:
            # Create app configuration
            config = AppConfig(
                app_name="Multimodal Comparator",
                version="2.0.0",
                api_base_url="http://localhost:8000",
                default_theme="light",
                language="en",
                debug_mode=True,
                performance_monitoring=True
            )
            
            # Create modern app
            self.modern_app = MultimodalComparatorApp(config)
            
            # Initialize asynchronously
            asyncio.create_task(self._initialize_modern_app())
            
            logger.info("Modern architecture integration setup completed")
            
        except Exception as e:
            logger.error(f"Failed to setup modern integration: {e}")
            self.modern_app = None
    
    async def _initialize_modern_app(self):
        """Initialize modern application asynchronously"""
        try:
            if self.modern_app:
                success = await self.modern_app.initialize()
                if success:
                    self.app_state = "ready"
                    self.state_changed.emit("ready")
                    logger.info("Modern application initialized successfully")
                else:
                    self.app_state = "error"
                    self.state_changed.emit("error")
                    logger.error("Modern application initialization failed")
        except Exception as e:
            logger.error(f"Modern app initialization error: {e}")
            self.app_state = "error"
            self.state_changed.emit("error")
    
    def _process_async_events(self):
        """Process async events in Qt event loop"""
        try:
            # Get current event loop or create new one
            loop = asyncio.get_event_loop()
            
            # Process pending async tasks
            if loop.is_running():
                # Schedule async tasks to run
                pass
            
        except Exception as e:
            # Create new event loop if none exists
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            except Exception as inner_e:
                logger.debug(f"Event loop management: {inner_e}")
    
    def _on_comparison_completed(self, results: Dict[str, Any]):
        """Handle comparison completion from PyQt6 components"""
        try:
            logger.info("Comparison completed, integrating with modern architecture")
            
            # Update modern architecture components
            if self.modern_app and self.modern_app.state == AppState.READY:
                asyncio.create_task(self._sync_results_to_modern(results))
            
            # Emit integration signal
            self.component_updated.emit("comparison_results", results)
            
        except Exception as e:
            logger.error(f"Error handling comparison completion: {e}")
    
    async def _sync_results_to_modern(self, results: Dict[str, Any]):
        """Sync results to modern architecture"""
        try:
            if self.modern_app:
                # Update global state
                await self.modern_app.state_manager.set_state("comparison_results", results)
                await self.modern_app.state_manager.set_state("comparison_in_progress", False)
                
                # Update results display component if available
                if self.modern_app.results_display:
                    await self.modern_app.results_display.update(
                        new_state={"results": [results]}
                    )
                
                logger.info("Results synced to modern architecture")
                
        except Exception as e:
            logger.error(f"Failed to sync results to modern architecture: {e}")
    
    def get_modern_component_render(self, component_id: str) -> Optional[Dict[str, Any]]:
        """Get render output from modern component"""
        try:
            if self.modern_app and self.modern_app.component_manager:
                return asyncio.create_task(
                    self.modern_app.component_manager.get_component_render(component_id)
                ).result()
        except Exception as e:
            logger.error(f"Failed to get modern component render: {e}")
        return None
    
    def update_modern_component(self, component_id: str, props: Dict[str, Any] = None, 
                              state: Dict[str, Any] = None):
        """Update modern component"""
        try:
            if self.modern_app and self.modern_app.component_manager:
                asyncio.create_task(
                    self.modern_app.component_manager.update_component(component_id, props, state)
                )
        except Exception as e:
            logger.error(f"Failed to update modern component: {e}")
    
    def navigate_to_route(self, path: str, params: Dict[str, Any] = None):
        """Navigate to route in modern architecture"""
        try:
            if self.modern_app and self.modern_app.router:
                asyncio.create_task(
                    self.modern_app.router.navigate_to(path, params)
                )
        except Exception as e:
            logger.error(f"Failed to navigate to route: {e}")
    
    def get_application_state(self) -> Dict[str, Any]:
        """Get complete application state"""
        state = {
            "qt_state": self.app_state,
            "modern_available": MODERN_ARCH_AVAILABLE,
            "components": {
                "qt_components": list(self.qt_components.keys()),
                "modern_components": list(self.modern_components.keys())
            }
        }
        
        if self.modern_app:
            try:
                modern_render = asyncio.create_task(self.modern_app.render()).result()
                state["modern_app"] = modern_render
            except Exception as e:
                logger.error(f"Failed to get modern app state: {e}")
                state["modern_app"] = {"error": str(e)}
        
        return state
    
    def closeEvent(self, event):
        """Handle application close"""
        try:
            # Cleanup modern architecture
            if self.modern_app:
                # Stop async timer
                self.async_timer.stop()
                
                # Cleanup components
                for component_id in list(self.modern_app.component_manager.components.keys()):
                    asyncio.create_task(
                        self.modern_app.component_manager.destroy_component(component_id)
                    )
            
            # Cleanup Qt components
            for widget in self.qt_components.values():
                if hasattr(widget, 'cleanup'):
                    widget.cleanup()
            
            logger.info("Application cleanup completed")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        
        super().closeEvent(event)


def create_application() -> QApplication:
    """Create and configure the QApplication"""
    app = QApplication(sys.argv)
    app.setApplicationName("Multimodal Comparator")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("Multimodal Research")
    
    # Set application style
    app.setStyle('Fusion')  # Modern cross-platform style
    
    return app


def main():
    """Main application entry point"""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create QApplication
    app = create_application()
    
    # Create main window
    main_window = HybridApplication()
    main_window.show()
    
    # Setup async event loop integration
    if MODERN_ARCH_AVAILABLE:
        # Create event loop
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        except Exception as e:
            logger.warning(f"Failed to setup event loop: {e}")
    
    # Run application
    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()