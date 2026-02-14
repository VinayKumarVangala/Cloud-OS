"""
CloudOS Error Handling Module

Provides centralized error handling, custom exceptions, and error reporting
for all CloudOS components.
"""

import sys
import traceback
from enum import Enum
from typing import Optional, Dict, Any, Callable
from functools import wraps
from datetime import datetime


class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCategory(Enum):
    """Error categories for classification"""
    AUTHENTICATION = "authentication"
    CLOUD_SYNC = "cloud_sync"
    FILE_SYSTEM = "file_system"
    NETWORK = "network"
    SECURITY = "security"
    SYSTEM = "system"
    UI = "ui"
    CONFIGURATION = "configuration"


class CloudOSError(Exception):
    """Base exception class for CloudOS"""
    
    def __init__(
        self,
        message: str,
        category: ErrorCategory = ErrorCategory.SYSTEM,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None
    ):
        super().__init__(message)
        self.message = message
        self.category = category
        self.severity = severity
        self.error_code = error_code or self._generate_error_code()
        self.details = details or {}
        self.original_exception = original_exception
        self.timestamp = datetime.utcnow()
    
    def _generate_error_code(self) -> str:
        """Generate unique error code"""
        return f"CLOUDOS_{self.category.value.upper()}_{id(self) % 10000:04d}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary for logging/reporting"""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "category": self.category.value,
            "severity": self.severity.value,
            "timestamp": self.timestamp.isoformat(),
            "details": self.details,
            "original_exception": str(self.original_exception) if self.original_exception else None
        }


class AuthenticationError(CloudOSError):
    """Authentication related errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.AUTHENTICATION, **kwargs)


class CloudSyncError(CloudOSError):
    """Cloud synchronization errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.CLOUD_SYNC, **kwargs)


class FileSystemError(CloudOSError):
    """File system operation errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.FILE_SYSTEM, **kwargs)


class NetworkError(CloudOSError):
    """Network related errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.NETWORK, **kwargs)


class SecurityError(CloudOSError):
    """Security related errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.SECURITY, severity=ErrorSeverity.HIGH, **kwargs)


class ConfigurationError(CloudOSError):
    """Configuration related errors"""
    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.CONFIGURATION, **kwargs)


class ErrorHandler:
    """Centralized error handler for CloudOS"""
    
    def __init__(self):
        self.error_callbacks: Dict[ErrorCategory, list] = {}
        self.global_callbacks: list = []
    
    def register_callback(self, callback: Callable, category: Optional[ErrorCategory] = None):
        """Register error callback for specific category or globally"""
        if category:
            if category not in self.error_callbacks:
                self.error_callbacks[category] = []
            self.error_callbacks[category].append(callback)
        else:
            self.global_callbacks.append(callback)
    
    def handle_error(self, error: CloudOSError) -> bool:
        """Handle error with registered callbacks"""
        try:
            # Execute category-specific callbacks
            if error.category in self.error_callbacks:
                for callback in self.error_callbacks[error.category]:
                    callback(error)
            
            # Execute global callbacks
            for callback in self.global_callbacks:
                callback(error)
            
            return True
        except Exception as e:
            print(f"Error in error handler: {e}", file=sys.stderr)
            return False
    
    def create_error_report(self, error: CloudOSError) -> str:
        """Create detailed error report"""
        report = f"""
CloudOS Error Report
==================
Error Code: {error.error_code}
Category: {error.category.value}
Severity: {error.severity.value}
Timestamp: {error.timestamp.isoformat()}
Message: {error.message}

Details:
{self._format_details(error.details)}

Stack Trace:
{self._get_stack_trace(error)}
"""
        return report
    
    def _format_details(self, details: Dict[str, Any]) -> str:
        """Format error details for display"""
        if not details:
            return "No additional details"
        
        formatted = []
        for key, value in details.items():
            formatted.append(f"  {key}: {value}")
        return "\n".join(formatted)
    
    def _get_stack_trace(self, error: CloudOSError) -> str:
        """Get formatted stack trace"""
        if error.original_exception:
            return "".join(traceback.format_exception(
                type(error.original_exception),
                error.original_exception,
                error.original_exception.__traceback__
            ))
        return "No stack trace available"


# Global error handler instance
_error_handler = ErrorHandler()


def error_handler(
    category: ErrorCategory = ErrorCategory.SYSTEM,
    severity: ErrorSeverity = ErrorSeverity.MEDIUM,
    reraise: bool = True
):
    """Decorator for automatic error handling"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except CloudOSError:
                # Re-raise CloudOS errors as-is
                raise
            except Exception as e:
                # Convert other exceptions to CloudOSError
                cloudos_error = CloudOSError(
                    message=f"Error in {func.__name__}: {str(e)}",
                    category=category,
                    severity=severity,
                    original_exception=e
                )
                _error_handler.handle_error(cloudos_error)
                
                if reraise:
                    raise cloudos_error
                return None
        return wrapper
    return decorator


def get_error_handler() -> ErrorHandler:
    """Get global error handler instance"""
    return _error_handler