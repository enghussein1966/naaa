"""
Modern UI Components
مكونات واجهة المستخدم الحديثة

Provides modern, reusable UI components with built-in accessibility,
theming, and interaction handling.
"""

import asyncio
import logging
import time
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from abc import ABC, abstractmethod

from .component_manager import BaseComponent, ComponentType, ComponentMetadata
from .layout_manager import LayoutManager, ResponsiveLayout, ResponsiveBreakpoint, LayoutType

logger = logging.getLogger(__name__)

class ButtonVariant(Enum):
    """Button variants"""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    SUCCESS = "success"
    WARNING = "warning"
    DANGER = "danger"
    INFO = "info"
    GHOST = "ghost"

class InputType(Enum):
    """Input types"""
    TEXT = "text"
    EMAIL = "email"
    PASSWORD = "password"
    NUMBER = "number"
    FILE = "file"
    TEXTAREA = "textarea"
    SELECT = "select"
    CHECKBOX = "checkbox"
    RADIO = "radio"

class ModalSize(Enum):
    """Modal sizes"""
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    EXTRA_LARGE = "extra_large"
    FULL_SCREEN = "full_screen"

@dataclass
class Theme:
    """UI theme configuration"""
    primary_color: str = "#007bff"
    secondary_color: str = "#6c757d"
    success_color: str = "#28a745"
    warning_color: str = "#ffc107"
    danger_color: str = "#dc3545"
    info_color: str = "#17a2b8"
    light_color: str = "#f8f9fa"
    dark_color: str = "#343a40"
    background_color: str = "#ffffff"
    text_color: str = "#212529"
    border_radius: str = "0.375rem"
    spacing_unit: str = "1rem"
    font_family: str = "Inter, -apple-system, BlinkMacSystemFont, sans-serif"
    animation_duration: str = "0.15s"

class Button(BaseComponent):
    """Modern button component"""
    
    def __init__(self, component_id: str, variant: ButtonVariant = ButtonVariant.PRIMARY):
        metadata = ComponentMetadata(
            name="Button",
            type=ComponentType.WIDGET,
            description="Modern button component with variants and interactions",
            version="1.0.0"
        )
        super().__init__(component_id, metadata)
        self.variant = variant
        self.is_loading = False
        self.is_disabled = False
        self.click_handlers: List[Callable] = []
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize button"""
        try:
            self.props = props or {}
            self.variant = ButtonVariant(self.props.get('variant', ButtonVariant.PRIMARY.value))
            self.is_loading = self.props.get('loading', False)
            self.is_disabled = self.props.get('disabled', False)
            
            if 'onClick' in self.props:
                self.add_click_handler(self.props['onClick'])
            
            return True
            
        except Exception as e:
            logger.error(f"Button {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount button"""
        return True
    
    async def unmount(self) -> bool:
        """Unmount button"""
        return True
    
    async def render(self) -> Dict[str, Any]:
        """Render button"""
        try:
            css_classes = [
                "btn",
                f"btn-{self.variant.value}",
                "loading" if self.is_loading else "",
                "disabled" if self.is_disabled else ""
            ]
            
            return {
                "type": "button",
                "id": self.id,
                "className": " ".join(filter(None, css_classes)),
                "children": self.props.get('children', ''),
                "disabled": self.is_disabled or self.is_loading,
                "onClick": self._handle_click,
                "props": self.props,
                "loading": self.is_loading
            }
            
        except Exception as e:
            logger.error(f"Button {self.id} render failed: {e}")
            return {}
    
    def add_click_handler(self, handler: Callable):
        """Add click handler"""
        self.click_handlers.append(handler)
    
    async def _handle_click(self, event: Dict[str, Any] = None):
        """Handle click event"""
        if self.is_disabled or self.is_loading:
            return
        
        for handler in self.click_handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                logger.error(f"Button {self.id} click handler error: {e}")
    
    async def set_loading(self, loading: bool):
        """Set loading state"""
        self.is_loading = loading
        await self.update(new_state={"loading": loading})

class Input(BaseComponent):
    """Modern input component"""
    
    def __init__(self, component_id: str, input_type: InputType = InputType.TEXT):
        metadata = ComponentMetadata(
            name="Input",
            type=ComponentType.WIDGET,
            description="Modern input component with validation and formatting",
            version="1.0.0"
        )
        super().__init__(component_id, metadata)
        self.input_type = input_type
        self.value = ""
        self.error_message = ""
        self.is_valid = True
        self.validators: List[Callable] = []
        self.change_handlers: List[Callable] = []
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize input"""
        try:
            self.props = props or {}
            self.input_type = InputType(self.props.get('type', InputType.TEXT.value))
            self.value = self.props.get('value', '')
            
            if 'onChange' in self.props:
                self.add_change_handler(self.props['onChange'])
            
            if 'validators' in self.props:
                self.validators = self.props['validators']
            
            return True
            
        except Exception as e:
            logger.error(f"Input {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount input"""
        return True
    
    async def unmount(self) -> bool:
        """Unmount input"""
        return True
    
    async def render(self) -> Dict[str, Any]:
        """Render input"""
        try:
            css_classes = [
                "form-control",
                "is-invalid" if not self.is_valid else "",
                self.props.get('className', '')
            ]
            
            render_data = {
                "type": "input",
                "id": self.id,
                "inputType": self.input_type.value,
                "className": " ".join(filter(None, css_classes)),
                "value": self.value,
                "placeholder": self.props.get('placeholder', ''),
                "required": self.props.get('required', False),
                "disabled": self.props.get('disabled', False),
                "onChange": self._handle_change,
                "props": self.props
            }
            
            if not self.is_valid and self.error_message:
                render_data["errorMessage"] = self.error_message
            
            return render_data
            
        except Exception as e:
            logger.error(f"Input {self.id} render failed: {e}")
            return {}
    
    def add_change_handler(self, handler: Callable):
        """Add change handler"""
        self.change_handlers.append(handler)
    
    def add_validator(self, validator: Callable):
        """Add validator"""
        self.validators.append(validator)
    
    async def _handle_change(self, event: Dict[str, Any]):
        """Handle change event"""
        try:
            new_value = event.get('value', '')
            await self.set_value(new_value)
            
            for handler in self.change_handlers:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
                    
        except Exception as e:
            logger.error(f"Input {self.id} change handler error: {e}")
    
    async def set_value(self, value: str):
        """Set input value"""
        self.value = value
        await self._validate()
        await self.update(new_state={"value": value, "valid": self.is_valid})
    
    async def _validate(self) -> bool:
        """Validate input value"""
        self.is_valid = True
        self.error_message = ""
        
        for validator in self.validators:
            try:
                if asyncio.iscoroutinefunction(validator):
                    result = await validator(self.value)
                else:
                    result = validator(self.value)
                
                if isinstance(result, dict) and not result.get('valid', True):
                    self.is_valid = False
                    self.error_message = result.get('message', 'Invalid input')
                    break
                elif isinstance(result, bool) and not result:
                    self.is_valid = False
                    self.error_message = "Invalid input"
                    break
                    
            except Exception as e:
                logger.error(f"Input {self.id} validation error: {e}")
                self.is_valid = False
                self.error_message = "Validation error"
                break
        
        return self.is_valid

class Modal(BaseComponent):
    """Modern modal component"""
    
    def __init__(self, component_id: str, size: ModalSize = ModalSize.MEDIUM):
        metadata = ComponentMetadata(
            name="Modal",
            type=ComponentType.MODAL,
            description="Modern modal dialog with backdrop and animations",
            version="1.0.0"
        )
        super().__init__(component_id, metadata)
        self.size = size
        self.is_open = False
        self.close_handlers: List[Callable] = []
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize modal"""
        try:
            self.props = props or {}
            self.size = ModalSize(self.props.get('size', ModalSize.MEDIUM.value))
            self.is_open = self.props.get('open', False)
            
            if 'onClose' in self.props:
                self.add_close_handler(self.props['onClose'])
            
            return True
            
        except Exception as e:
            logger.error(f"Modal {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount modal"""
        return True
    
    async def unmount(self) -> bool:
        """Unmount modal"""
        return True
    
    async def render(self) -> Dict[str, Any]:
        """Render modal"""
        try:
            if not self.is_open:
                return {"type": "empty", "id": self.id}
            
            # Render children
            children_render = []
            for child in self.children:
                child_render = await child.render()
                if child_render:
                    children_render.append(child_render)
            
            return {
                "type": "modal",
                "id": self.id,
                "className": f"modal modal-{self.size.value}",
                "open": self.is_open,
                "title": self.props.get('title', ''),
                "closable": self.props.get('closable', True),
                "backdrop": self.props.get('backdrop', True),
                "children": children_render,
                "onClose": self._handle_close,
                "props": self.props
            }
            
        except Exception as e:
            logger.error(f"Modal {self.id} render failed: {e}")
            return {}
    
    def add_close_handler(self, handler: Callable):
        """Add close handler"""
        self.close_handlers.append(handler)
    
    async def open(self):
        """Open modal"""
        self.is_open = True
        await self.update(new_state={"open": True})
    
    async def close(self):
        """Close modal"""
        self.is_open = False
        await self.update(new_state={"open": False})
        await self._handle_close()
    
    async def _handle_close(self, event: Dict[str, Any] = None):
        """Handle close event"""
        for handler in self.close_handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                logger.error(f"Modal {self.id} close handler error: {e}")

class Card(BaseComponent):
    """Modern card component"""
    
    def __init__(self, component_id: str):
        metadata = ComponentMetadata(
            name="Card",
            type=ComponentType.WIDGET,
            description="Modern card component with header, body, and footer",
            version="1.0.0"
        )
        super().__init__(component_id, metadata)
        self.header_content = ""
        self.footer_content = ""
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize card"""
        try:
            self.props = props or {}
            self.header_content = self.props.get('header', '')
            self.footer_content = self.props.get('footer', '')
            return True
            
        except Exception as e:
            logger.error(f"Card {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount card"""
        return True
    
    async def unmount(self) -> bool:
        """Unmount card"""
        return True
    
    async def render(self) -> Dict[str, Any]:
        """Render card"""
        try:
            # Render children
            children_render = []
            for child in self.children:
                child_render = await child.render()
                if child_render:
                    children_render.append(child_render)
            
            return {
                "type": "card",
                "id": self.id,
                "className": f"card {self.props.get('className', '')}",
                "header": self.header_content,
                "footer": self.footer_content,
                "children": children_render,
                "props": self.props
            }
            
        except Exception as e:
            logger.error(f"Card {self.id} render failed: {e}")
            return {}

class ProgressBar(BaseComponent):
    """Modern progress bar component"""
    
    def __init__(self, component_id: str):
        metadata = ComponentMetadata(
            name="ProgressBar",
            type=ComponentType.WIDGET,
            description="Modern progress bar with animations and variants",
            version="1.0.0"
        )
        super().__init__(component_id, metadata)
        self.progress = 0
        self.is_indeterminate = False
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize progress bar"""
        try:
            self.props = props or {}
            self.progress = self.props.get('progress', 0)
            self.is_indeterminate = self.props.get('indeterminate', False)
            return True
            
        except Exception as e:
            logger.error(f"ProgressBar {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount progress bar"""
        return True
    
    async def unmount(self) -> bool:
        """Unmount progress bar"""
        return True
    
    async def render(self) -> Dict[str, Any]:
        """Render progress bar"""
        try:
            css_classes = [
                "progress-bar",
                "indeterminate" if self.is_indeterminate else "",
                self.props.get('className', '')
            ]
            
            return {
                "type": "progress",
                "id": self.id,
                "className": " ".join(filter(None, css_classes)),
                "progress": self.progress,
                "indeterminate": self.is_indeterminate,
                "label": self.props.get('label', ''),
                "showPercentage": self.props.get('showPercentage', True),
                "props": self.props
            }
            
        except Exception as e:
            logger.error(f"ProgressBar {self.id} render failed: {e}")
            return {}
    
    async def set_progress(self, progress: float):
        """Set progress value"""
        self.progress = max(0, min(100, progress))
        await self.update(new_state={"progress": self.progress})

class ComparisonResultCard(BaseComponent):
    """Specialized comparison result card component"""
    
    def __init__(self, component_id: str):
        metadata = ComponentMetadata(
            name="ComparisonResultCard",
            type=ComponentType.WIDGET,
            description="Specialized card for displaying comparison results",
            version="1.0.0",
            capabilities=["comparison", "visualization", "interactive"]
        )
        super().__init__(component_id, metadata)
        self.similarity_score = 0.0
        self.comparison_data = {}
        self.is_expanded = False
    
    async def initialize(self, props: Dict[str, Any] = None) -> bool:
        """Initialize comparison result card"""
        try:
            self.props = props or {}
            self.similarity_score = self.props.get('similarity_score', 0.0)
            self.comparison_data = self.props.get('comparison_data', {})
            self.is_expanded = self.props.get('expanded', False)
            return True
            
        except Exception as e:
            logger.error(f"ComparisonResultCard {self.id} initialization failed: {e}")
            return False
    
    async def mount(self) -> bool:
        """Mount comparison result card"""
        return True
    
    async def unmount(self) -> bool:
        """Unmount comparison result card"""
        return True
    
    async def render(self) -> Dict[str, Any]:
        """Render comparison result card"""
        try:
            score_color = self._get_score_color(self.similarity_score)
            
            return {
                "type": "comparison_card",
                "id": self.id,
                "className": f"comparison-result-card {self.props.get('className', '')}",
                "similarity_score": self.similarity_score,
                "score_color": score_color,
                "comparison_data": self.comparison_data,
                "expanded": self.is_expanded,
                "onToggleExpand": self._handle_toggle_expand,
                "props": self.props
            }
            
        except Exception as e:
            logger.error(f"ComparisonResultCard {self.id} render failed: {e}")
            return {}
    
    def _get_score_color(self, score: float) -> str:
        """Get color based on similarity score"""
        if score >= 0.8:
            return "success"
        elif score >= 0.6:
            return "warning"
        else:
            return "danger"
    
    async def _handle_toggle_expand(self, event: Dict[str, Any] = None):
        """Handle expand/collapse toggle"""
        self.is_expanded = not self.is_expanded
        await self.update(new_state={"expanded": self.is_expanded})
    
    async def update_comparison_data(self, data: Dict[str, Any]):
        """Update comparison data"""
        self.comparison_data = data
        self.similarity_score = data.get('similarity_score', 0.0)
        await self.update(new_state={
            "comparison_data": data,
            "similarity_score": self.similarity_score
        })