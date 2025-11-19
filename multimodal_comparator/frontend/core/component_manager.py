"""
Advanced Component Management System
نظام إدارة المكونات المتقدم

Provides centralized component lifecycle management, state synchronization,
and advanced component registration with dependency injection.
"""

import asyncio
import logging
import time
from typing import Dict, List, Any, Optional, Type, Callable
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import weakref
from concurrent.futures import ThreadPoolExecutor
import threading
import json

logger = logging.getLogger(__name__)

class ComponentLifecycle(Enum):
    """Component lifecycle states"""
    UNINITIALIZED = "uninitialized"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    MOUNTING = "mounting"
    MOUNTED = "mounted"
    UPDATING = "updating"
    UPDATED = "updated"
    UNMOUNTING = "unmounting"
    UNMOUNTED = "unmounted"
    ERROR = "error"
    DESTROYED = "destroyed"

class ComponentType(Enum):
    """Component types"""
    CONTAINER = "container"
    WIDGET = "widget"
    SERVICE = "service"
    LAYOUT = "layout"
    MODAL = "modal"
    OVERLAY = "overlay"

@dataclass
class ComponentMetadata:
    """Component metadata"""
    name: str
    type: ComponentType
    description: str
    version: str
    dependencies: List[str] = field(default_factory=list)
    capabilities: List[str] = field(default_factory=list)
    configuration: Dict[str, Any] = field(default_factory=dict)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)

class BaseComponent(ABC):
    """Base component class with lifecycle management"""
    
    def __init__(self, component_id: str, metadata: ComponentMetadata):
        self.id = component_id
        self.metadata = metadata
        self.lifecycle_state = ComponentLifecycle.UNINITIALIZED
        self.parent: Optional['BaseComponent'] = None
        self.children: List['BaseComponent'] = []
        self.props: Dict[str, Any] = {}
        self.state: Dict[str, Any] = {}
        self.refs: Dict[str, Any] = {}
        self.event_handlers: Dict[str, List[Callable]] = {}
        self.last_updated = time.time()
        self._cleanup_callbacks: List[Callable] = []
        
    @abstractmethod
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize component"""
        pass
    
    @abstractmethod
    async def mount(self) -> bool:
        """Mount component"""
        pass
    
    @abstractmethod
    async def unmount(self) -> bool:
        """Unmount component"""
        pass
    
    @abstractmethod
    async def render(self) -> Dict[str, Any]:
        """Render component"""
        pass
    
    async def update(self, new_props: Dict[str, Any] = None, new_state: Dict[str, Any] = None) -> bool:
        """Update component"""
        try:
            self.lifecycle_state = ComponentLifecycle.UPDATING
            
            if new_props:
                self.props.update(new_props)
            
            if new_state:
                self.state.update(new_state)
            
            self.last_updated = time.time()
            await self._trigger_lifecycle_event("update")
            
            self.lifecycle_state = ComponentLifecycle.UPDATED
            return True
            
        except Exception as e:
            logger.error(f"Component {self.id} update failed: {e}")
            self.lifecycle_state = ComponentLifecycle.ERROR
            return False
    
    def add_child(self, child: 'BaseComponent'):
        """Add child component"""
        if child not in self.children:
            self.children.append(child)
            child.parent = self
    
    def remove_child(self, child: 'BaseComponent'):
        """Remove child component"""
        if child in self.children:
            self.children.remove(child)
            child.parent = None
    
    def add_event_handler(self, event: str, handler: Callable):
        """Add event handler"""
        if event not in self.event_handlers:
            self.event_handlers[event] = []
        self.event_handlers[event].append(handler)
    
    async def emit_event(self, event: str, data: Any = None):
        """Emit event to handlers"""
        if event in self.event_handlers:
            for handler in self.event_handlers[event]:
                try:
                    if asyncio.iscoroutinefunction(handler):
                        await handler(data)
                    else:
                        handler(data)
                except Exception as e:
                    logger.error(f"Event handler error in {self.id}: {e}")
    
    async def _trigger_lifecycle_event(self, event: str):
        """Trigger lifecycle event"""
        await self.emit_event(f"lifecycle_{event}", {
            "component_id": self.id,
            "state": self.lifecycle_state.value,
            "timestamp": time.time()
        })

class ComponentManager:
    """Advanced component management system"""
    
    def __init__(self):
        self.components: Dict[str, BaseComponent] = {}
        self.component_registry: Dict[str, Type[BaseComponent]] = {}
        self.dependency_graph: Dict[str, List[str]] = {}
        self.lifecycle_listeners: Dict[ComponentLifecycle, List[Callable]] = {}
        self.state_synchronizer = ComponentStateSynchronizer()
        self.performance_monitor = ComponentPerformanceMonitor()
        self.executor = ThreadPoolExecutor(max_workers=8)
        self._lock = threading.RLock()
        
    def register_component_type(self, name: str, component_class: Type[BaseComponent]):
        """Register component type"""
        with self._lock:
            self.component_registry[name] = component_class
            logger.info(f"Registered component type: {name}")
    
    async def create_component(self, component_type: str, component_id: str, 
                             metadata: ComponentMetadata, 
                             props: Dict[str, Any] = None) -> Optional[BaseComponent]:
        """Create component instance"""
        try:
            if component_type not in self.component_registry:
                logger.error(f"Component type {component_type} not registered")
                return None
            
            component_class = self.component_registry[component_type]
            component = component_class(component_id, metadata)
            
            # Initialize component
            component.lifecycle_state = ComponentLifecycle.INITIALIZING
            await component.initialize(props or {})
            component.lifecycle_state = ComponentLifecycle.INITIALIZED
            
            # Register component
            with self._lock:
                self.components[component_id] = component
            
            # Setup dependency tracking
            await self._setup_dependencies(component)
            
            # Start monitoring
            self.performance_monitor.start_monitoring(component)
            
            logger.info(f"Created component: {component_id}")
            return component
            
        except Exception as e:
            logger.error(f"Component creation failed: {e}")
            return None
    
    async def mount_component(self, component_id: str) -> bool:
        """Mount component"""
        component = self.components.get(component_id)
        if not component:
            return False
        
        try:
            component.lifecycle_state = ComponentLifecycle.MOUNTING
            
            # Mount dependencies first
            for dep_id in self.dependency_graph.get(component_id, []):
                if dep_id in self.components:
                    await self.mount_component(dep_id)
            
            # Mount component
            result = await component.mount()
            if result:
                component.lifecycle_state = ComponentLifecycle.MOUNTED
                await self._notify_lifecycle_change(component, ComponentLifecycle.MOUNTED)
            
            return result
            
        except Exception as e:
            logger.error(f"Component {component_id} mount failed: {e}")
            component.lifecycle_state = ComponentLifecycle.ERROR
            return False
    
    async def unmount_component(self, component_id: str) -> bool:
        """Unmount component"""
        component = self.components.get(component_id)
        if not component:
            return False
        
        try:
            component.lifecycle_state = ComponentLifecycle.UNMOUNTING
            
            # Unmount children first
            for child in component.children.copy():
                await self.unmount_component(child.id)
            
            # Unmount component
            result = await component.unmount()
            if result:
                component.lifecycle_state = ComponentLifecycle.UNMOUNTED
                await self._notify_lifecycle_change(component, ComponentLifecycle.UNMOUNTED)
            
            return result
            
        except Exception as e:
            logger.error(f"Component {component_id} unmount failed: {e}")
            component.lifecycle_state = ComponentLifecycle.ERROR
            return False
    
    async def destroy_component(self, component_id: str) -> bool:
        """Destroy component"""
        component = self.components.get(component_id)
        if not component:
            return False
        
        try:
            # Unmount first
            await self.unmount_component(component_id)
            
            # Cleanup
            self.performance_monitor.stop_monitoring(component)
            
            # Remove from registry
            with self._lock:
                del self.components[component_id]
                if component_id in self.dependency_graph:
                    del self.dependency_graph[component_id]
            
            component.lifecycle_state = ComponentLifecycle.DESTROYED
            await self._notify_lifecycle_change(component, ComponentLifecycle.DESTROYED)
            
            logger.info(f"Destroyed component: {component_id}")
            return True
            
        except Exception as e:
            logger.error(f"Component {component_id} destroy failed: {e}")
            return False
    
    async def update_component(self, component_id: str, props: Dict[str, Any] = None, 
                             state: Dict[str, Any] = None) -> bool:
        """Update component"""
        component = self.components.get(component_id)
        if not component:
            return False
        
        return await component.update(props, state)
    
    async def get_component_render(self, component_id: str) -> Optional[Dict[str, Any]]:
        """Get component render output"""
        component = self.components.get(component_id)
        if not component or component.lifecycle_state != ComponentLifecycle.MOUNTED:
            return None
        
        try:
            return await component.render()
        except Exception as e:
            logger.error(f"Component {component_id} render failed: {e}")
            return None
    
    def add_lifecycle_listener(self, lifecycle: ComponentLifecycle, callback: Callable):
        """Add lifecycle listener"""
        if lifecycle not in self.lifecycle_listeners:
            self.lifecycle_listeners[lifecycle] = []
        self.lifecycle_listeners[lifecycle].append(callback)
    
    async def _setup_dependencies(self, component: BaseComponent):
        """Setup component dependencies"""
        dependencies = component.metadata.dependencies
        if dependencies:
            self.dependency_graph[component.id] = dependencies
    
    async def _notify_lifecycle_change(self, component: BaseComponent, lifecycle: ComponentLifecycle):
        """Notify lifecycle change"""
        if lifecycle in self.lifecycle_listeners:
            for callback in self.lifecycle_listeners[lifecycle]:
                try:
                    await callback(component)
                except Exception as e:
                    logger.error(f"Lifecycle listener error: {e}")

class ComponentStateSynchronizer:
    """Component state synchronization system"""
    
    def __init__(self):
        self.state_store: Dict[str, Any] = {}
        self.subscribers: Dict[str, List[BaseComponent]] = {}
        self._lock = threading.RLock()
    
    def subscribe(self, component: BaseComponent, state_keys: List[str]):
        """Subscribe component to state changes"""
        with self._lock:
            for key in state_keys:
                if key not in self.subscribers:
                    self.subscribers[key] = []
                if component not in self.subscribers[key]:
                    self.subscribers[key].append(component)
    
    def unsubscribe(self, component: BaseComponent, state_keys: List[str] = None):
        """Unsubscribe component from state changes"""
        with self._lock:
            if state_keys is None:
                # Unsubscribe from all
                for subscribers_list in self.subscribers.values():
                    if component in subscribers_list:
                        subscribers_list.remove(component)
            else:
                for key in state_keys:
                    if key in self.subscribers and component in self.subscribers[key]:
                        self.subscribers[key].remove(component)
    
    async def update_state(self, key: str, value: Any):
        """Update global state and notify subscribers"""
        with self._lock:
            self.state_store[key] = value
            
            if key in self.subscribers:
                for component in self.subscribers[key]:
                    try:
                        await component.update(new_state={key: value})
                    except Exception as e:
                        logger.error(f"State synchronization error for {component.id}: {e}")

class ComponentPerformanceMonitor:
    """Component performance monitoring"""
    
    def __init__(self):
        self.metrics: Dict[str, Dict[str, Any]] = {}
        self.monitoring: Dict[str, bool] = {}
        self._lock = threading.RLock()
    
    def start_monitoring(self, component: BaseComponent):
        """Start monitoring component"""
        with self._lock:
            self.monitoring[component.id] = True
            self.metrics[component.id] = {
                "render_times": [],
                "update_times": [],
                "mount_time": 0,
                "memory_usage": 0,
                "error_count": 0
            }
    
    def stop_monitoring(self, component: BaseComponent):
        """Stop monitoring component"""
        with self._lock:
            self.monitoring[component.id] = False
    
    def record_render_time(self, component_id: str, render_time: float):
        """Record render time"""
        with self._lock:
            if component_id in self.metrics:
                self.metrics[component_id]["render_times"].append(render_time)
                # Keep only last 100 measurements
                if len(self.metrics[component_id]["render_times"]) > 100:
                    self.metrics[component_id]["render_times"].pop(0)
    
    def get_performance_summary(self, component_id: str) -> Dict[str, Any]:
        """Get performance summary"""
        with self._lock:
            if component_id not in self.metrics:
                return {}
            
            metrics = self.metrics[component_id]
            render_times = metrics["render_times"]
            
            return {
                "component_id": component_id,
                "avg_render_time": sum(render_times) / len(render_times) if render_times else 0,
                "max_render_time": max(render_times) if render_times else 0,
                "min_render_time": min(render_times) if render_times else 0,
                "total_renders": len(render_times),
                "memory_usage": metrics["memory_usage"],
                "error_count": metrics["error_count"]
            }