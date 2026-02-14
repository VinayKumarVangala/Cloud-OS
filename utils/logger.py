"""
CloudOS Logging Module

Provides centralized logging configuration and management for all CloudOS components.
Supports multiple log levels, file rotation, and structured logging.
"""

import os
import sys
import logging
import logging.handlers
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path
from enum import Enum

from .config_manager import get_config


class LogLevel(Enum):
    """Log levels"""
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    CRITICAL = logging.CRITICAL


class CloudOSLogger:
    """CloudOS logging manager"""
    
    def __init__(self, name: str = "cloudos"):
        self.name = name
        self.logger = logging.getLogger(name)
        self._configured = False
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger configuration"""
        if self._configured:
            return
        
        config = get_config()
        
        # Set log level
        log_level = getattr(logging, config.get('LOG_LEVEL', 'INFO').upper())
        self.logger.setLevel(log_level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler with rotation
        log_file_path = config.get('LOG_FILE_PATH', '/var/log/cloudos/cloudos.log')
        self._ensure_log_directory(log_file_path)
        
        max_log_size = int(config.get('MAX_LOG_SIZE', 100)) * 1024 * 1024  # Convert MB to bytes
        backup_count = int(config.get('LOG_BACKUP_COUNT', 5))
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file_path,
            maxBytes=max_log_size,
            backupCount=backup_count
        )
        file_handler.setLevel(log_level)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Error file handler (separate file for errors and above)
        error_log_path = log_file_path.replace('.log', '_error.log')
        error_handler = logging.handlers.RotatingFileHandler(
            error_log_path,
            maxBytes=max_log_size,
            backupCount=backup_count
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_formatter)
        self.logger.addHandler(error_handler)
        
        self._configured = True
    
    def _ensure_log_directory(self, log_file_path: str):
        """Ensure log directory exists"""
        log_dir = Path(log_file_path).parent
        log_dir.mkdir(parents=True, exist_ok=True)
    
    def debug(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log debug message"""
        self._log_with_context(logging.DEBUG, message, extra)
    
    def info(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log info message"""
        self._log_with_context(logging.INFO, message, extra)
    
    def warning(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log warning message"""
        self._log_with_context(logging.WARNING, message, extra)
    
    def error(self, message: str, extra: Optional[Dict[str, Any]] = None, exc_info: bool = False):
        """Log error message"""
        self._log_with_context(logging.ERROR, message, extra, exc_info=exc_info)
    
    def critical(self, message: str, extra: Optional[Dict[str, Any]] = None, exc_info: bool = False):
        """Log critical message"""
        self._log_with_context(logging.CRITICAL, message, extra, exc_info=exc_info)
    
    def _log_with_context(self, level: int, message: str, extra: Optional[Dict[str, Any]] = None, exc_info: bool = False):
        """Log message with additional context"""
        if extra:
            context_str = " | ".join([f"{k}={v}" for k, v in extra.items()])
            message = f"{message} | {context_str}"
        
        self.logger.log(level, message, exc_info=exc_info)
    
    def log_function_call(self, func_name: str, args: tuple = (), kwargs: Dict[str, Any] = None):
        """Log function call with parameters"""
        kwargs = kwargs or {}
        args_str = ", ".join([str(arg) for arg in args])
        kwargs_str = ", ".join([f"{k}={v}" for k, v in kwargs.items()])
        params = ", ".join(filter(None, [args_str, kwargs_str]))
        self.debug(f"Calling {func_name}({params})")
    
    def log_performance(self, operation: str, duration: float, extra: Optional[Dict[str, Any]] = None):
        """Log performance metrics"""
        perf_data = {"operation": operation, "duration_ms": round(duration * 1000, 2)}
        if extra:
            perf_data.update(extra)
        self.info(f"Performance: {operation} completed in {duration:.3f}s", extra=perf_data)
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security-related events"""
        security_data = {"event_type": event_type, "timestamp": datetime.utcnow().isoformat()}
        security_data.update(details)
        self.warning(f"Security Event: {event_type}", extra=security_data)
    
    def log_cloud_operation(self, provider: str, operation: str, status: str, details: Optional[Dict[str, Any]] = None):
        """Log cloud operations"""
        cloud_data = {
            "provider": provider,
            "operation": operation,
            "status": status
        }
        if details:
            cloud_data.update(details)
        
        level = logging.INFO if status == "success" else logging.ERROR
        self._log_with_context(level, f"Cloud Operation: {provider} {operation} - {status}", cloud_data)
    
    def log_sync_event(self, file_path: str, action: str, status: str, details: Optional[Dict[str, Any]] = None):
        """Log file synchronization events"""
        sync_data = {
            "file_path": file_path,
            "action": action,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        }
        if details:
            sync_data.update(details)
        
        level = logging.INFO if status == "success" else logging.WARNING
        self._log_with_context(level, f"Sync: {action} {file_path} - {status}", sync_data)
    
    def log_user_action(self, user_id: str, action: str, details: Optional[Dict[str, Any]] = None):
        """Log user actions for audit trail"""
        user_data = {
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.utcnow().isoformat()
        }
        if details:
            user_data.update(details)
        
        self.info(f"User Action: {user_id} - {action}", extra=user_data)


# Global logger instances
_loggers: Dict[str, CloudOSLogger] = {}


def get_logger(name: str = "cloudos") -> CloudOSLogger:
    """Get or create logger instance"""
    if name not in _loggers:
        _loggers[name] = CloudOSLogger(name)
    return _loggers[name]


def setup_logging(config_override: Optional[Dict[str, Any]] = None):
    """Setup logging configuration globally"""
    # This function can be called to reconfigure all loggers
    global _loggers
    _loggers.clear()  # Clear existing loggers to force reconfiguration


# Performance logging decorator
def log_performance(logger_name: str = "cloudos"):
    """Decorator to log function performance"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            import time
            logger = get_logger(logger_name)
            
            start_time = time.time()
            logger.log_function_call(func.__name__, args, kwargs)
            
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                logger.log_performance(func.__name__, duration)
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.log_performance(func.__name__, duration, {"status": "error", "error": str(e)})
                raise
        
        return wrapper
    return decorator