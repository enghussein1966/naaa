"""
Centralized Logging Configuration
Provides consistent logging across the entire application
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
import colorama
from colorama import Fore, Style

# Initialize colorama for cross-platform colored output
colorama.init(autoreset=True)

class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support for console output"""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.MAGENTA + Style.BRIGHT
    }
    
    def format(self, record):
        # Add color to levelname
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{Style.RESET_ALL}"
        
        # Format the message
        formatted = super().format(record)
        
        # Reset levelname for other handlers
        record.levelname = levelname
        
        return formatted

class LoggerManager:
    """Manages application-wide logging configuration"""
    
    def __init__(self):
        self._loggers = {}
        self._configured = False
    
    def configure_logging(self, config):
        """Configure logging based on configuration"""
        if self._configured:
            return
        
        # Create logs directory
        if config.logging.file_path:
            log_file = Path(config.logging.file_path)
            log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Create root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, config.logging.level.value))
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Console handler
        if config.logging.enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, config.logging.level.value))
            
            # Use colored formatter for console
            console_formatter = ColoredFormatter(
                fmt=config.logging.format,
                datefmt=config.logging.date_format
            )
            console_handler.setFormatter(console_formatter)
            root_logger.addHandler(console_handler)
        
        # File handler
        if config.logging.enable_file and config.logging.file_path:
            file_handler = logging.handlers.RotatingFileHandler(
                filename=config.logging.file_path,
                maxBytes=config.logging.max_file_size_mb * 1024 * 1024,
                backupCount=config.logging.backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(getattr(logging, config.logging.level.value))
            
            # Use standard formatter for file
            file_formatter = logging.Formatter(
                fmt=config.logging.format,
                datefmt=config.logging.date_format
            )
            file_handler.setFormatter(file_formatter)
            root_logger.addHandler(file_handler)
        
        # Set configured flag
        self._configured = True
        
        # Log configuration complete
        logger = self.get_logger("LoggerManager")
        logger.info("Logging configuration completed")
        logger.debug(f"Log level: {config.logging.level.value}")
        logger.debug(f"Console logging: {config.logging.enable_console}")
        logger.debug(f"File logging: {config.logging.enable_file}")
        if config.logging.file_path:
            logger.debug(f"Log file: {config.logging.file_path}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """Get a logger instance for the given name"""
        if name not in self._loggers:
            self._loggers[name] = logging.getLogger(name)
        return self._loggers[name]
    
    def set_level(self, level: str, logger_name: Optional[str] = None):
        """Set logging level for a specific logger or root logger"""
        log_level = getattr(logging, level.upper())
        
        if logger_name:
            logger = self.get_logger(logger_name)
            logger.setLevel(log_level)
        else:
            logging.getLogger().setLevel(log_level)
    
    def add_file_handler(self, filepath: str, logger_name: Optional[str] = None, level: str = "INFO"):
        """Add a file handler to a specific logger"""
        file_handler = logging.handlers.RotatingFileHandler(
            filename=filepath,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, level.upper()))
        
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        if logger_name:
            logger = self.get_logger(logger_name)
            logger.addHandler(file_handler)
        else:
            logging.getLogger().addHandler(file_handler)

# Global logger manager instance
logger_manager = LoggerManager()

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logger_manager.get_logger(name)

def configure_logging(config):
    """Configure application logging"""
    logger_manager.configure_logging(config)

# Convenience function for getting module loggers
def get_module_logger(module_file: str) -> logging.Logger:
    """Get a logger for a module based on its file path"""
    module_path = Path(module_file)
    module_name = module_path.stem
    if module_path.parent.name != "multimodal_comparator":
        module_name = f"{module_path.parent.name}.{module_name}"
    return get_logger(module_name)