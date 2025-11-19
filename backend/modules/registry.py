"""
Module registry for plug-and-play AI services
"""
import os
import importlib
from typing import Dict, Any, Callable, List
from ..logging_config import logger


class ModuleRegistry:
    """Registry for AI analysis modules"""
    
    def __init__(self):
        """Initialize module registry"""
        self.modules: Dict[str, Dict[str, Any]] = {}
        self.module_paths: List[str] = []
        self._discover_modules()
    
    def _discover_modules(self):
        """Discover and register modules from predefined paths"""
        # Add default module paths
        self.module_paths.extend([
            os.path.join(os.path.dirname(__file__), '..', 'services'),
            os.path.join(os.path.dirname(__file__), '..', 'tasks')
        ])
        
        # Add custom module paths from environment
        custom_paths = os.getenv('AI_MODULE_PATHS', '')
        if custom_paths:
            self.module_paths.extend(custom_paths.split(':'))
        
        # Discover modules in each path
        for path in self.module_paths:
            if os.path.exists(path):
                self._scan_directory(path)
    
    def _scan_directory(self, directory: str):
        """
        Scan directory for Python modules
        
        Args:
            directory: Directory to scan for modules
        """
        try:
            for filename in os.listdir(directory):
                if filename.endswith('.py') and not filename.startswith('__'):
                    module_name = filename[:-3]  # Remove .py extension
                    module_path = os.path.join(directory, filename)
                    self._register_module_from_file(module_name, module_path)
        except Exception as e:
            logger.error(f"Error scanning directory {directory}: {e}")
    
    def _register_module_from_file(self, module_name: str, file_path: str):
        """
        Register a module from a Python file
        
        Args:
            module_name: Name of the module
            file_path: Path to the Python file
        """
        try:
            # Load the module
            spec = importlib.util.spec_from_file_location(
                module_name, file_path
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Check if module has the required interface
            if hasattr(module, 'register_module'):
                module_info = module.register_module()
                if isinstance(module_info, dict) and 'name' in module_info:
                    self.modules[module_info['name']] = module_info
                    logger.info(f"Registered module: {module_info['name']}")
                else:
                    logger.warning(
                        f"Module {module_name} returned invalid "
                        f"registration info"
                    )
            else:
                logger.debug(
                    f"Module {module_name} does not have "
                    f"register_module function"
                )
                
        except Exception as e:
            logger.error(f"Error registering module {module_name}: {e}")
    
    def register_module(
        self, 
        name: str, 
        description: str,
        analyze_function: Callable,
        supported_inputs: List[str],
        version: str = "1.0.0"
    ):
        """
        Register a new AI analysis module
        
        Args:
            name: Name of the module
            description: Description of the module
            analyze_function: Function to perform analysis
            supported_inputs: List of supported input types
            version: Version of the module
        """
        module_info = {
            'name': name,
            'description': description,
            'analyze_function': analyze_function,
            'supported_inputs': supported_inputs,
            'version': version
        }
        
        self.modules[name] = module_info
        logger.info(f"Registered module: {name}")
    
    def get_module(self, name: str) -> Dict[str, Any]:
        """
        Get a registered module by name
        
        Args:
            name: Name of the module
            
        Returns:
            Module information dictionary
        """
        return self.modules.get(name, {})
    
    def get_all_modules(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all registered modules
        
        Returns:
            Dictionary of all registered modules
        """
        return self.modules
    
    def get_modules_by_input_type(
        self, input_type: str
    ) -> List[Dict[str, Any]]:
        """
        Get modules that support a specific input type
        
        Args:
            input_type: Input type to filter by
            
        Returns:
            List of modules that support the input type
        """
        result = []
        for module in self.modules.values():
            if input_type in module.get('supported_inputs', []):
                result.append(module)
        return result
    
    def analyze_with_module(
        self, 
        module_name: str, 
        input_data: Any,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Perform analysis using a specific module
        
        Args:
            module_name: Name of the module to use
            input_data: Input data for analysis
            **kwargs: Additional arguments for the analysis function
            
        Returns:
            Analysis results
        """
        module = self.get_module(module_name)
        if not module:
            return {
                'success': False,
                'error': f"Module {module_name} not found"
            }
        
        try:
            analyze_function = module['analyze_function']
            result = analyze_function(input_data, **kwargs)
            return {
                'success': True,
                'module': module_name,
                'result': result
            }
        except Exception as e:
            logger.error(f"Error analyzing with module {module_name}: {e}")
            return {
                'success': False,
                'module': module_name,
                'error': str(e)
            }


# Global module registry instance
module_registry = ModuleRegistry()