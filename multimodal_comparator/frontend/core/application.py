"""
Modern Application Structure
هيكل التطبيق الحديث

Provides application-level state management, routing, and component orchestration
for the multimodal comparator frontend.
"""

import asyncio
import logging
import time
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
import json
import weakref

from .component_manager import ComponentManager, BaseComponent, ComponentMetadata, ComponentType
from .layout_manager import LayoutManager, ResponsiveContainer, ResponsiveLayout, ResponsiveBreakpoint, LayoutType
from .ui_components import Button, Input, Modal, Card, ProgressBar, ComparisonResultCard, ButtonVariant, InputType

logger = logging.getLogger(__name__)

class AppState(Enum):
    """Application states"""
    INITIALIZING = "initializing"
    LOADING = "loading"
    READY = "ready"
    PROCESSING = "processing"
    ERROR = "error"

class RouteType(Enum):
    """Route types"""
    PAGE = "page"
    MODAL = "modal"
    DRAWER = "drawer"
    TAB = "tab"

@dataclass
class Route:
    """Route configuration"""
    path: str
    name: str
    component_id: str
    type: RouteType = RouteType.PAGE
    requires_auth: bool = False
    permissions: List[str] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AppConfig:
    """Application configuration"""
    app_name: str
    version: str
    api_base_url: str
    default_theme: str = "light"
    language: str = "en"
    debug_mode: bool = False
    performance_monitoring: bool = True

class ApplicationStateManager:
    """Application-level state management"""
    
    def __init__(self):
        self.global_state: Dict[str, Any] = {}
        self.component_states: Dict[str, Dict[str, Any]] = {}
        self.subscribers: Dict[str, List[Callable]] = {}
        self.middleware: List[Callable] = []
        self.history: List[Dict[str, Any]] = []
        self.max_history_size = 100
        self._lock = asyncio.Lock()
    
    async def set_state(self, key: str, value: Any, component_id: str = None):
        """Set state value"""
        async with self._lock:
            if component_id:
                if component_id not in self.component_states:
                    self.component_states[component_id] = {}
                old_value = self.component_states[component_id].get(key)
                self.component_states[component_id][key] = value
            else:
                old_value = self.global_state.get(key)
                self.global_state[key] = value
            
            # Record change in history
            change_record = {
                "timestamp": time.time(),
                "key": key,
                "old_value": old_value,
                "new_value": value,
                "component_id": component_id
            }
            self.history.append(change_record)
            
            # Limit history size
            if len(self.history) > self.max_history_size:
                self.history.pop(0)
            
            # Apply middleware
            for middleware in self.middleware:
                try:
                    await middleware(change_record)
                except Exception as e:
                    logger.error(f"Middleware error: {e}")
            
            # Notify subscribers
            await self._notify_subscribers(key, value, component_id)
    
    async def get_state(self, key: str, component_id: str = None, default: Any = None) -> Any:
        """Get state value"""
        async with self._lock:
            if component_id:
                return self.component_states.get(component_id, {}).get(key, default)
            return self.global_state.get(key, default)
    
    async def subscribe(self, key: str, callback: Callable, component_id: str = None):
        """Subscribe to state changes"""
        subscription_key = f"{component_id}:{key}" if component_id else key
        
        if subscription_key not in self.subscribers:
            self.subscribers[subscription_key] = []
        
        self.subscribers[subscription_key].append(callback)
    
    async def unsubscribe(self, key: str, callback: Callable, component_id: str = None):
        """Unsubscribe from state changes"""
        subscription_key = f"{component_id}:{key}" if component_id else key
        
        if subscription_key in self.subscribers:
            try:
                self.subscribers[subscription_key].remove(callback)
            except ValueError:
                pass
    
    def add_middleware(self, middleware: Callable):
        """Add state change middleware"""
        self.middleware.append(middleware)
    
    async def _notify_subscribers(self, key: str, value: Any, component_id: str = None):
        """Notify subscribers of state changes"""
        subscription_key = f"{component_id}:{key}" if component_id else key
        
        # Notify specific subscribers
        if subscription_key in self.subscribers:
            for callback in self.subscribers[subscription_key]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(key, value)
                    else:
                        callback(key, value)
                except Exception as e:
                    logger.error(f"Subscriber notification error: {e}")
        
        # Notify global subscribers for component state changes
        if component_id and key in self.subscribers:
            for callback in self.subscribers[key]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(key, value)
                    else:
                        callback(key, value)
                except Exception as e:
                    logger.error(f"Global subscriber notification error: {e}")

class Router:
    """Application router"""
    
    def __init__(self, state_manager: ApplicationStateManager):
        self.routes: Dict[str, Route] = {}
        self.current_route: Optional[Route] = None
        self.route_history: List[str] = []
        self.state_manager = state_manager
        self.navigation_guards: List[Callable] = []
        self.route_change_handlers: List[Callable] = []
    
    def add_route(self, route: Route):
        """Add route"""
        self.routes[route.path] = route
        logger.info(f"Added route: {route.path}")
    
    def add_navigation_guard(self, guard: Callable):
        """Add navigation guard"""
        self.navigation_guards.append(guard)
    
    def add_route_change_handler(self, handler: Callable):
        """Add route change handler"""
        self.route_change_handlers.append(handler)
    
    async def navigate_to(self, path: str, params: Dict[str, Any] = None) -> bool:
        """Navigate to route"""
        try:
            if path not in self.routes:
                logger.error(f"Route not found: {path}")
                return False
            
            route = self.routes[path]
            
            # Check navigation guards
            for guard in self.navigation_guards:
                try:
                    if asyncio.iscoroutinefunction(guard):
                        allowed = await guard(route, params)
                    else:
                        allowed = guard(route, params)
                    
                    if not allowed:
                        logger.info(f"Navigation to {path} blocked by guard")
                        return False
                except Exception as e:
                    logger.error(f"Navigation guard error: {e}")
                    return False
            
            # Update current route
            old_route = self.current_route
            self.current_route = route
            
            # Update route history
            self.route_history.append(path)
            if len(self.route_history) > 50:  # Limit history
                self.route_history.pop(0)
            
            # Update state
            await self.state_manager.set_state("current_route", {
                "path": path,
                "name": route.name,
                "params": params or {}
            })
            
            # Notify route change handlers
            for handler in self.route_change_handlers:
                try:
                    if asyncio.iscoroutinefunction(handler):
                        await handler(old_route, route, params)
                    else:
                        handler(old_route, route, params)
                except Exception as e:
                    logger.error(f"Route change handler error: {e}")
            
            logger.info(f"Navigated to: {path}")
            return True
            
        except Exception as e:
            logger.error(f"Navigation error: {e}")
            return False
    
    async def go_back(self) -> bool:
        """Navigate back in history"""
        if len(self.route_history) > 1:
            self.route_history.pop()  # Remove current
            previous_path = self.route_history[-1]
            return await self.navigate_to(previous_path)
        return False
    
    def get_current_route(self) -> Optional[Route]:
        """Get current route"""
        return self.current_route

class MultimodalComparatorApp:
    """Main application class"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.state = AppState.INITIALIZING
        self.component_manager = ComponentManager()
        self.layout_manager = LayoutManager()
        self.state_manager = ApplicationStateManager()
        self.router = Router(self.state_manager)
        
        # Core components
        self.main_container: Optional[ResponsiveContainer] = None
        self.header_component: Optional[BaseComponent] = None
        self.footer_component: Optional[BaseComponent] = None
        self.sidebar_component: Optional[BaseComponent] = None
        
        # Feature components
        self.media_upload_component: Optional[BaseComponent] = None
        self.comparison_interface: Optional[BaseComponent] = None
        self.results_display: Optional[BaseComponent] = None
        
        # Error handling
        self.error_handlers: List[Callable] = []
        
        # Performance monitoring
        self.performance_metrics = {
            "load_time": 0,
            "render_times": [],
            "memory_usage": 0,
            "active_components": 0
        }
    
    async def initialize(self) -> bool:
        """Initialize application"""
        try:
            self.state = AppState.LOADING
            start_time = time.time()
            
            # Initialize core systems
            await self._setup_component_types()
            await self._setup_routes()
            await self._setup_state_management()
            await self._create_core_components()
            
            # Setup error handling
            self._setup_error_handling()
            
            # Calculate load time
            self.performance_metrics["load_time"] = time.time() - start_time
            
            self.state = AppState.READY
            logger.info(f"Application initialized in {self.performance_metrics['load_time']:.2f}s")
            
            return True
            
        except Exception as e:
            logger.error(f"Application initialization failed: {e}")
            self.state = AppState.ERROR
            return False
    
    async def _setup_component_types(self):
        """Setup component type registrations"""
        # Register UI components
        self.component_manager.register_component_type("Button", Button)
        self.component_manager.register_component_type("Input", Input)
        self.component_manager.register_component_type("Modal", Modal)
        self.component_manager.register_component_type("Card", Card)
        self.component_manager.register_component_type("ProgressBar", ProgressBar)
        self.component_manager.register_component_type("ComparisonResultCard", ComparisonResultCard)
        self.component_manager.register_component_type("ResponsiveContainer", ResponsiveContainer)
        
        # Register specialized components
        self.component_manager.register_component_type("MediaUploadWidget", MediaUploadWidget)
        self.component_manager.register_component_type("ComparisonInterface", ComparisonInterface)
        self.component_manager.register_component_type("ResultsDisplay", ResultsDisplay)
    
    async def _setup_routes(self):
        """Setup application routes"""
        routes = [
            Route("/", "Home", "main_page", RouteType.PAGE),
            Route("/upload", "Upload Media", "upload_page", RouteType.PAGE),
            Route("/compare", "Compare Media", "compare_page", RouteType.PAGE),
            Route("/results", "Results", "results_page", RouteType.PAGE),
            Route("/settings", "Settings", "settings_modal", RouteType.MODAL, requires_auth=True),
            Route("/help", "Help", "help_modal", RouteType.MODAL)
        ]
        
        for route in routes:
            self.router.add_route(route)
        
        # Add navigation guards
        self.router.add_navigation_guard(self._auth_guard)
        
        # Add route change handlers
        self.router.add_route_change_handler(self._on_route_change)
    
    async def _setup_state_management(self):
        """Setup application state management"""
        # Initialize global state
        await self.state_manager.set_state("app_config", self.config.__dict__)
        await self.state_manager.set_state("user_authenticated", False)
        await self.state_manager.set_state("upload_progress", 0)
        await self.state_manager.set_state("comparison_in_progress", False)
        await self.state_manager.set_state("comparison_results", [])
        
        # Add state middleware
        self.state_manager.add_middleware(self._state_logger_middleware)
        self.state_manager.add_middleware(self._performance_tracking_middleware)
    
    async def _create_core_components(self):
        """Create core application components"""
        # Create main container
        self.main_container = await self.component_manager.create_component(
            "ResponsiveContainer",
            "main_container",
            ComponentMetadata(
                name="MainContainer",
                type=ComponentType.CONTAINER,
                description="Main application container",
                version="1.0.0"
            ),
            {"className": "app-main-container"}
        )
        
        if self.main_container:
            await self.component_manager.mount_component("main_container")
        
        # Create feature components
        await self._create_media_upload_component()
        await self._create_comparison_interface()
        await self._create_results_display()
    
    async def _create_media_upload_component(self):
        """Create media upload component"""
        self.media_upload_component = await self.component_manager.create_component(
            "MediaUploadWidget",
            "media_upload",
            ComponentMetadata(
                name="MediaUpload",
                type=ComponentType.WIDGET,
                description="Media upload widget",
                version="1.0.0"
            )
        )
    
    async def _create_comparison_interface(self):
        """Create comparison interface component"""
        self.comparison_interface = await self.component_manager.create_component(
            "ComparisonInterface",
            "comparison_interface",
            ComponentMetadata(
                name="ComparisonInterface",
                type=ComponentType.WIDGET,
                description="Media comparison interface",
                version="1.0.0"
            )
        )
    
    async def _create_results_display(self):
        """Create results display component"""
        self.results_display = await self.component_manager.create_component(
            "ResultsDisplay",
            "results_display",
            ComponentMetadata(
                name="ResultsDisplay",
                type=ComponentType.WIDGET,
                description="Comparison results display",
                version="1.0.0"
            )
        )
    
    def _setup_error_handling(self):
        """Setup error handling"""
        self.error_handlers.append(self._log_error)
        self.error_handlers.append(self._notify_user_error)
    
    async def _auth_guard(self, route: Route, params: Dict[str, Any] = None) -> bool:
        """Authentication guard"""
        if route.requires_auth:
            is_authenticated = await self.state_manager.get_state("user_authenticated")
            return bool(is_authenticated)
        return True
    
    async def _on_route_change(self, old_route: Optional[Route], new_route: Route, params: Dict[str, Any] = None):
        """Handle route changes"""
        logger.info(f"Route changed: {old_route.path if old_route else 'None'} -> {new_route.path}")
        
        # Update page title
        await self.state_manager.set_state("page_title", new_route.name)
        
        # Track navigation
        self.performance_metrics.setdefault("navigation_count", 0)
        self.performance_metrics["navigation_count"] += 1
    
    async def _state_logger_middleware(self, change_record: Dict[str, Any]):
        """State change logging middleware"""
        if self.config.debug_mode:
            logger.debug(f"State change: {change_record}")
    
    async def _performance_tracking_middleware(self, change_record: Dict[str, Any]):
        """Performance tracking middleware"""
        if self.config.performance_monitoring:
            # Track state change frequency
            self.performance_metrics.setdefault("state_changes", 0)
            self.performance_metrics["state_changes"] += 1
    
    async def _log_error(self, error: Exception, context: Dict[str, Any] = None):
        """Log error"""
        logger.error(f"Application error: {error}", extra=context)
    
    async def _notify_user_error(self, error: Exception, context: Dict[str, Any] = None):
        """Notify user of error"""
        # Create error notification
        error_message = str(error) if self.config.debug_mode else "An error occurred"
        await self.state_manager.set_state("error_message", error_message)
    
    async def render(self) -> Dict[str, Any]:
        """Render entire application"""
        try:
            if self.state != AppState.READY:
                return {"type": "loading", "state": self.state.value}
            
            # Get current route
            current_route = self.router.get_current_route()
            
            # Render main container
            main_render = None
            if self.main_container:
                main_render = await self.component_manager.get_component_render("main_container")
            
            return {
                "type": "application",
                "state": self.state.value,
                "config": self.config.__dict__,
                "current_route": {
                    "path": current_route.path if current_route else "/",
                    "name": current_route.name if current_route else "Home"
                },
                "main_content": main_render,
                "performance": self.performance_metrics
            }
            
        except Exception as e:
            logger.error(f"Application render failed: {e}")
            return {"type": "error", "message": str(e)}

# Specialized component implementations
class MediaUploadWidget(BaseComponent):
    """Media upload widget"""
    
    def __init__(self, component_id: str, metadata: ComponentMetadata):
        super().__init__(component_id, metadata)
        self.upload_progress = 0
        self.uploaded_files = []
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        self.props = props or {}
        return True
    
    async def mount(self) -> bool:
        return True
    
    async def unmount(self) -> bool:
        return True
    
    async def render(self) -> Dict[str, Any]:
        return {
            "type": "media_upload",
            "id": self.id,
            "upload_progress": self.upload_progress,
            "uploaded_files": self.uploaded_files,
            "props": self.props
        }

class ComparisonInterface(BaseComponent):
    """Comparison interface component"""
    
    def __init__(self, component_id: str, metadata: ComponentMetadata):
        super().__init__(component_id, metadata)
        self.selected_files = []
        self.comparison_settings = {}
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        self.props = props or {}
        return True
    
    async def mount(self) -> bool:
        return True
    
    async def unmount(self) -> bool:
        return True
    
    async def render(self) -> Dict[str, Any]:
        return {
            "type": "comparison_interface",
            "id": self.id,
            "selected_files": self.selected_files,
            "comparison_settings": self.comparison_settings,
            "props": self.props
        }

class ResultsDisplay(BaseComponent):
    """Results display component"""
    
    def __init__(self, component_id: str, metadata: ComponentMetadata):
        super().__init__(component_id, metadata)
        self.results = []
        self.display_mode = "grid"
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        self.props = props or {}
        return True
    
    async def mount(self) -> bool:
        return True
    
    async def unmount(self) -> bool:
        return True
    
    async def render(self) -> Dict[str, Any]:
        return {
            "type": "results_display",
            "id": self.id,
            "results": self.results,
            "display_mode": self.display_mode,
            "props": self.props
        }