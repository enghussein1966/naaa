"""
Modern Layout Management System
نظام إدارة التخطيط الحديث

Provides flexible, responsive layout management with grid system,
responsive breakpoints, and dynamic layout adaptation.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod
import json

from .component_manager import BaseComponent, ComponentType, ComponentMetadata

logger = logging.getLogger(__name__)

class LayoutType(Enum):
    """Layout types"""
    GRID = "grid"
    FLEXBOX = "flexbox"
    ABSOLUTE = "absolute"
    RELATIVE = "relative"
    FIXED = "fixed"
    STICKY = "sticky"

class ResponsiveBreakpoint(Enum):
    """Responsive breakpoints"""
    XS = "xs"  # < 576px
    SM = "sm"  # >= 576px
    MD = "md"  # >= 768px
    LG = "lg"  # >= 992px
    XL = "xl"  # >= 1200px
    XXL = "xxl"  # >= 1400px

@dataclass
class LayoutConstraints:
    """Layout constraints"""
    min_width: Optional[int] = None
    max_width: Optional[int] = None
    min_height: Optional[int] = None
    max_height: Optional[int] = None
    aspect_ratio: Optional[float] = None
    flexible: bool = True

@dataclass
class GridPosition:
    """Grid position configuration"""
    row: int
    column: int
    row_span: int = 1
    column_span: int = 1
    order: int = 0

@dataclass
class ResponsiveLayout:
    """Responsive layout configuration"""
    breakpoint: ResponsiveBreakpoint
    layout_type: LayoutType
    grid_position: Optional[GridPosition] = None
    flex_grow: float = 0
    flex_shrink: float = 1
    flex_basis: str = "auto"
    width: str = "auto"
    height: str = "auto"
    display: str = "block"

class LayoutManager:
    """Advanced layout management system"""
    
    def __init__(self):
        self.layouts: Dict[str, Dict[ResponsiveBreakpoint, ResponsiveLayout]] = {}
        self.constraints: Dict[str, LayoutConstraints] = {}
        self.current_breakpoint = ResponsiveBreakpoint.LG
        self.viewport_size = (1200, 800)
        self.grid_system = GridSystem()
        self.animation_system = LayoutAnimationSystem()
        
    def register_component_layout(self, component_id: str, 
                                layouts: Dict[ResponsiveBreakpoint, ResponsiveLayout],
                                constraints: LayoutConstraints = None):
        """Register component layout configuration"""
        self.layouts[component_id] = layouts
        if constraints:
            self.constraints[component_id] = constraints
        
        logger.info(f"Registered layout for component: {component_id}")
    
    def update_viewport(self, width: int, height: int):
        """Update viewport size and recalculate breakpoint"""
        self.viewport_size = (width, height)
        
        # Determine current breakpoint
        if width < 576:
            self.current_breakpoint = ResponsiveBreakpoint.XS
        elif width < 768:
            self.current_breakpoint = ResponsiveBreakpoint.SM
        elif width < 992:
            self.current_breakpoint = ResponsiveBreakpoint.MD
        elif width < 1200:
            self.current_breakpoint = ResponsiveBreakpoint.LG
        elif width < 1400:
            self.current_breakpoint = ResponsiveBreakpoint.XL
        else:
            self.current_breakpoint = ResponsiveBreakpoint.XXL
    
    def get_component_layout(self, component_id: str) -> Optional[ResponsiveLayout]:
        """Get current layout for component"""
        if component_id not in self.layouts:
            return None
        
        component_layouts = self.layouts[component_id]
        
        # Find best matching layout for current breakpoint
        breakpoint_priority = [
            self.current_breakpoint,
            ResponsiveBreakpoint.LG,
            ResponsiveBreakpoint.MD,
            ResponsiveBreakpoint.SM,
            ResponsiveBreakpoint.XS
        ]
        
        for breakpoint in breakpoint_priority:
            if breakpoint in component_layouts:
                return component_layouts[breakpoint]
        
        return None
    
    def calculate_layout_styles(self, component_id: str) -> Dict[str, Any]:
        """Calculate CSS styles for component layout"""
        layout = self.get_component_layout(component_id)
        if not layout:
            return {}
        
        styles = {
            "display": layout.display,
            "width": layout.width,
            "height": layout.height
        }
        
        if layout.layout_type == LayoutType.GRID and layout.grid_position:
            grid_styles = self.grid_system.calculate_grid_styles(layout.grid_position)
            styles.update(grid_styles)
        
        elif layout.layout_type == LayoutType.FLEXBOX:
            flex_styles = {
                "flex-grow": layout.flex_grow,
                "flex-shrink": layout.flex_shrink,
                "flex-basis": layout.flex_basis
            }
            styles.update(flex_styles)
        
        # Apply constraints
        if component_id in self.constraints:
            constraint_styles = self._apply_constraints(self.constraints[component_id])
            styles.update(constraint_styles)
        
        return styles
    
    def _apply_constraints(self, constraints: LayoutConstraints) -> Dict[str, Any]:
        """Apply layout constraints"""
        styles = {}
        
        if constraints.min_width is not None:
            styles["min-width"] = f"{constraints.min_width}px"
        if constraints.max_width is not None:
            styles["max-width"] = f"{constraints.max_width}px"
        if constraints.min_height is not None:
            styles["min-height"] = f"{constraints.min_height}px"
        if constraints.max_height is not None:
            styles["max-height"] = f"{constraints.max_height}px"
        if constraints.aspect_ratio is not None:
            styles["aspect-ratio"] = str(constraints.aspect_ratio)
        
        return styles
    
    def create_responsive_layout(self, component_id: str, 
                               base_layout: ResponsiveLayout) -> Dict[ResponsiveBreakpoint, ResponsiveLayout]:
        """Create responsive layout variations"""
        layouts = {}
        
        # Create variations for each breakpoint
        for breakpoint in ResponsiveBreakpoint:
            layout = ResponsiveLayout(
                breakpoint=breakpoint,
                layout_type=base_layout.layout_type,
                grid_position=base_layout.grid_position,
                flex_grow=base_layout.flex_grow,
                flex_shrink=base_layout.flex_shrink,
                flex_basis=base_layout.flex_basis,
                width=self._adapt_width_for_breakpoint(base_layout.width, breakpoint),
                height=base_layout.height,
                display=base_layout.display
            )
            layouts[breakpoint] = layout
        
        return layouts
    
    def _adapt_width_for_breakpoint(self, width: str, breakpoint: ResponsiveBreakpoint) -> str:
        """Adapt width for breakpoint"""
        if width == "auto":
            return width
        
        # Adaptive width based on breakpoint
        width_multipliers = {
            ResponsiveBreakpoint.XS: 1.0,
            ResponsiveBreakpoint.SM: 1.0,
            ResponsiveBreakpoint.MD: 0.8,
            ResponsiveBreakpoint.LG: 0.7,
            ResponsiveBreakpoint.XL: 0.6,
            ResponsiveBreakpoint.XXL: 0.5
        }
        
        # For percentage widths
        if width.endswith('%'):
            percentage = int(width[:-1])
            adapted_percentage = percentage * width_multipliers.get(breakpoint, 1.0)
            return f"{adapted_percentage:.1f}%"
        
        return width

class GridSystem:
    """CSS Grid system management"""
    
    def __init__(self, columns: int = 12, gap: str = "1rem"):
        self.columns = columns
        self.gap = gap
        self.grid_containers: Dict[str, GridContainer] = {}
    
    def create_grid_container(self, container_id: str, rows: int, columns: int = None) -> 'GridContainer':
        """Create grid container"""
        columns = columns or self.columns
        container = GridContainer(container_id, rows, columns, self.gap)
        self.grid_containers[container_id] = container
        return container
    
    def calculate_grid_styles(self, position: GridPosition) -> Dict[str, Any]:
        """Calculate grid item styles"""
        return {
            "grid-row": f"{position.row} / span {position.row_span}",
            "grid-column": f"{position.column} / span {position.column_span}",
            "order": position.order
        }

@dataclass
class GridContainer:
    """Grid container configuration"""
    id: str
    rows: int
    columns: int
    gap: str
    items: Dict[str, GridPosition] = field(default_factory=dict)
    
    def add_item(self, item_id: str, position: GridPosition):
        """Add item to grid"""
        self.items[item_id] = position
    
    def remove_item(self, item_id: str):
        """Remove item from grid"""
        if item_id in self.items:
            del self.items[item_id]
    
    def get_container_styles(self) -> Dict[str, Any]:
        """Get container CSS styles"""
        return {
            "display": "grid",
            "grid-template-rows": f"repeat({self.rows}, 1fr)",
            "grid-template-columns": f"repeat({self.columns}, 1fr)",
            "gap": self.gap
        }

class LayoutAnimationSystem:
    """Layout animation system"""
    
    def __init__(self):
        self.active_animations: Dict[str, Dict[str, Any]] = {}
        self.animation_queue: List[Dict[str, Any]] = []
    
    def animate_layout_change(self, component_id: str, 
                            from_layout: ResponsiveLayout,
                            to_layout: ResponsiveLayout,
                            duration: float = 0.3) -> Dict[str, Any]:
        """Animate layout change"""
        animation_config = {
            "component_id": component_id,
            "type": "layout_change",
            "duration": duration,
            "from": self._layout_to_styles(from_layout),
            "to": self._layout_to_styles(to_layout),
            "easing": "ease-in-out"
        }
        
        self.active_animations[component_id] = animation_config
        return animation_config
    
    def _layout_to_styles(self, layout: ResponsiveLayout) -> Dict[str, Any]:
        """Convert layout to CSS styles"""
        return {
            "width": layout.width,
            "height": layout.height,
            "display": layout.display,
            "flex-grow": layout.flex_grow,
            "flex-shrink": layout.flex_shrink,
            "flex-basis": layout.flex_basis
        }

class ResponsiveContainer(BaseComponent):
    """Responsive container component"""
    
    def __init__(self, component_id: str, layout_manager: LayoutManager):
        metadata = ComponentMetadata(
            name="ResponsiveContainer",
            type=ComponentType.CONTAINER,
            description="Responsive container with layout management",
            version="1.0.0"
        )
        super().__init__(component_id, metadata)
        self.layout_manager = layout_manager
        self.child_layouts: Dict[str, ResponsiveLayout] = {}
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize container"""
        try:
            self.props = props or {}
            
            # Setup default container layout
            default_layout = ResponsiveLayout(
                breakpoint=ResponsiveBreakpoint.LG,
                layout_type=LayoutType.GRID,
                width="100%",
                height="auto",
                display="grid"
            )
            
            responsive_layouts = self.layout_manager.create_responsive_layout(
                self.id, default_layout
            )
            
            self.layout_manager.register_component_layout(
                self.id, responsive_layouts
            )
            
            return True
            
        except Exception as e:
            logger.error(f"ResponsiveContainer {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount container"""
        try:
            # Mount all children
            for child in self.children:
                await child.mount()
            
            return True
            
        except Exception as e:
            logger.error(f"ResponsiveContainer {self.id} mount failed: {e}")
            return False
    
    async def unmount(self) -> bool:
        """Unmount container"""
        try:
            # Unmount all children
            for child in self.children:
                await child.unmount()
            
            return True
            
        except Exception as e:
            logger.error(f"ResponsiveContainer {self.id} unmount failed: {e}")
            return False
    
    async def render(self) -> Dict[str, Any]:
        """Render container"""
        try:
            # Get current layout styles
            styles = self.layout_manager.calculate_layout_styles(self.id)
            
            # Render children
            children_render = []
            for child in self.children:
                child_render = await child.render()
                if child_render:
                    children_render.append(child_render)
            
            return {
                "type": "container",
                "id": self.id,
                "className": f"responsive-container {self.props.get('className', '')}",
                "styles": styles,
                "children": children_render,
                "props": self.props
            }
            
        except Exception as e:
            logger.error(f"ResponsiveContainer {self.id} render failed: {e}")
            return {}
    
    def add_child_with_layout(self, child: BaseComponent, layout: ResponsiveLayout):
        """Add child with specific layout"""
        self.add_child(child)
        self.child_layouts[child.id] = layout
        
        # Register child layout
        responsive_layouts = self.layout_manager.create_responsive_layout(
            child.id, layout
        )
        self.layout_manager.register_component_layout(
            child.id, responsive_layouts
        )