"""
Base Connector Architecture for RAG Framework
Provides unified interface for all data source connectors with:
- Common interface (connect, validate, fetch, transform)
- Retry mechanism with exponential backoff
- Comprehensive logging at every stage
- Error handling and validation
- Health check monitoring
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from enum import Enum
import time
import logging
import json
import traceback
from functools import wraps


# ============================================
# ENUMS & CONSTANTS
# ============================================

class ConnectionStatus(Enum):
    """Connection status states"""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"
    RATE_LIMITED = "rate_limited"


class DataSourceType(Enum):
    """Supported data source types"""
    SHAREPOINT = "sharepoint"
    JIRA = "jira"
    AZURE_DEVOPS = "azure_devops"
    CONFLUENCE = "confluence"
    GITHUB = "github"
    SERVICENOW = "servicenow"
    AZURE_SEARCH = "azure_search"


# ============================================
# LOGGING CONFIGURATION
# ============================================

class ConnectorLogger:
    """Centralized logging for connectors with detailed tracking"""
    
    def __init__(self, connector_name: str, log_level: int = logging.INFO):
        self.connector_name = connector_name
        self.logger = logging.getLogger(f"RAG.Connector.{connector_name}")
        self.logger.setLevel(log_level)
        
        # Console handler with formatting
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f'[%(asctime)s] [%(levelname)s] [{connector_name}] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        self.operation_logs = []  # Store operation history
    
    def log_operation(self, operation: str, status: str, details: Dict[str, Any] = None):
        """Log an operation with structured data"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "connector": self.connector_name,
            "operation": operation,
            "status": status,
            "details": details or {}
        }
        self.operation_logs.append(log_entry)
        
        # Log to console
        if status == "success":
            self.logger.info(f"✅ {operation}: {details.get('message', 'Success')}")
        elif status == "error":
            self.logger.error(f"❌ {operation}: {details.get('error', 'Unknown error')}")
        elif status == "warning":
            self.logger.warning(f"⚠️ {operation}: {details.get('message', 'Warning')}")
        else:
            self.logger.info(f"ℹ️ {operation}: {details.get('message', 'In progress')}")
    
    def log_api_request(self, method: str, url: str, headers: Dict = None, body: Any = None):
        """Log API request details"""
        safe_headers = {k: v for k, v in (headers or {}).items() 
                       if k.lower() not in ['authorization', 'api-key', 'x-api-key']}
        
        self.logger.debug(f"📤 API Request: {method} {url}")
        self.logger.debug(f"   Headers: {json.dumps(safe_headers, indent=2)}")
        if body:
            self.logger.debug(f"   Body: {json.dumps(body, indent=2)}")
    
    def log_api_response(self, status_code: int, response_data: Any, duration: float):
        """Log API response details"""
        self.logger.debug(f"📥 API Response: Status {status_code} (took {duration:.2f}s)")
        
        if isinstance(response_data, dict) or isinstance(response_data, list):
            # Log summary of response structure
            if isinstance(response_data, dict):
                self.logger.debug(f"   Keys: {list(response_data.keys())}")
            elif isinstance(response_data, list):
                self.logger.debug(f"   Items: {len(response_data)}")
    
    def log_transformation(self, input_count: int, output_count: int, transformation: str):
        """Log data transformation details"""
        self.logger.info(f"🔄 Transformation '{transformation}': {input_count} → {output_count} items")
    
    def get_operation_history(self, limit: int = 50) -> List[Dict]:
        """Get recent operation history"""
        return self.operation_logs[-limit:]


# ============================================
# RETRY DECORATOR
# ============================================

def retry_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator for retrying operations with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts
        initial_delay: Initial delay in seconds
        max_delay: Maximum delay between retries
        exponential_base: Base for exponential backoff calculation
        exceptions: Tuple of exceptions to catch and retry
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt == max_attempts:
                        # Final attempt failed
                        if hasattr(args[0], 'logger'):
                            args[0].logger.log_operation(
                                func.__name__,
                                "error",
                                {
                                    "error": str(e),
                                    "attempts": attempt,
                                    "message": f"Failed after {max_attempts} attempts"
                                }
                            )
                        raise
                    
                    # Log retry attempt
                    if hasattr(args[0], 'logger'):
                        args[0].logger.log_operation(
                            func.__name__,
                            "warning",
                            {
                                "message": f"Attempt {attempt}/{max_attempts} failed, retrying in {delay:.1f}s",
                                "error": str(e)
                            }
                        )
                    
                    time.sleep(delay)
                    delay = min(delay * exponential_base, max_delay)
            
            raise last_exception
        
        return wrapper
    return decorator


# ============================================
# BASE CONNECTOR CLASS
# ============================================

class BaseConnector(ABC):
    """
    Abstract base class for all data source connectors
    Implements common functionality and enforces interface contracts
    """
    
    def __init__(self, connector_type: DataSourceType, config: Dict[str, Any]):
        """
        Initialize base connector
        
        Args:
            connector_type: Type of data source
            config: Configuration dictionary with connection parameters
        """
        self.connector_type = connector_type
        self.config = config
        self.status = ConnectionStatus.DISCONNECTED
        self.logger = ConnectorLogger(connector_type.value)
        
        # Metrics
        self.connection_time = None
        self.last_request_time = None
        self.total_requests = 0
        self.failed_requests = 0
        self.total_data_fetched = 0
        
        # Rate limiting
        self.rate_limit_remaining = None
        self.rate_limit_reset = None
        
        self.logger.log_operation(
            "initialize",
            "success",
            {"message": f"Connector initialized for {connector_type.value}"}
        )
    
    # ============================================
    # ABSTRACT METHODS (Must be implemented by subclasses)
    # ============================================
    
    @abstractmethod
    def connect(self) -> Dict[str, Any]:
        """
        Establish connection to data source
        
        Returns:
            Dict with connection result:
            {
                "status": "success" | "error",
                "message": str,
                "details": Dict with connection info
            }
        """
        pass
    
    @abstractmethod
    def validate_connection(self) -> Dict[str, Any]:
        """
        Validate existing connection and credentials
        
        Returns:
            Dict with validation result:
            {
                "status": "success" | "error",
                "is_valid": bool,
                "message": str,
                "details": Dict with validation info
            }
        """
        pass
    
    @abstractmethod
    def fetch_data(self, query: Optional[str] = None, filters: Optional[Dict] = None, **kwargs) -> Dict[str, Any]:
        """
        Fetch data from source
        
        Args:
            query: Search query or filter text
            filters: Additional filters (project, status, date range, etc.)
            **kwargs: Source-specific parameters
        
        Returns:
            Dict with fetch result:
            {
                "status": "success" | "error",
                "data": List of raw data items,
                "count": int,
                "metadata": Dict with pagination, timing, etc.
            }
        """
        pass
    
    @abstractmethod
    def transform_data(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """
        Transform raw data to unified format
        
        Args:
            raw_data: Raw data from data source
        
        Returns:
            List of transformed documents in unified format:
            {
                "id": str,
                "title": str,
                "content": str,
                "source": str,
                "source_type": str,
                "url": str,
                "metadata": Dict,
                "created_at": str,
                "updated_at": str
            }
        """
        pass
    
    # ============================================
    # COMMON METHODS (Implemented for all connectors)
    # ============================================
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get connector health status
        
        Returns:
            Dict with health information
        """
        return {
            "connector_type": self.connector_type.value,
            "status": self.status.value,
            "connected": self.status == ConnectionStatus.CONNECTED,
            "connection_time": self.connection_time.isoformat() if self.connection_time else None,
            "last_request_time": self.last_request_time.isoformat() if self.last_request_time else None,
            "metrics": {
                "total_requests": self.total_requests,
                "failed_requests": self.failed_requests,
                "success_rate": self._calculate_success_rate(),
                "total_data_fetched": self.total_data_fetched
            },
            "rate_limit": {
                "remaining": self.rate_limit_remaining,
                "reset": self.rate_limit_reset.isoformat() if self.rate_limit_reset else None
            } if self.rate_limit_remaining is not None else None
        }
    
    def _calculate_success_rate(self) -> float:
        """Calculate request success rate"""
        if self.total_requests == 0:
            return 100.0
        return ((self.total_requests - self.failed_requests) / self.total_requests) * 100
    
    def disconnect(self) -> Dict[str, Any]:
        """
        Disconnect from data source
        
        Returns:
            Dict with disconnect result
        """
        self.status = ConnectionStatus.DISCONNECTED
        self.logger.log_operation(
            "disconnect",
            "success",
            {"message": "Disconnected successfully"}
        )
        return {"status": "success", "message": "Disconnected"}
    
    def validate_config(self, required_fields: List[str]) -> Dict[str, Any]:
        """
        Validate configuration has required fields
        
        Args:
            required_fields: List of required config keys
        
        Returns:
            Dict with validation result
        """
        missing_fields = [field for field in required_fields if field not in self.config]
        
        if missing_fields:
            self.logger.log_operation(
                "validate_config",
                "error",
                {
                    "error": "Missing required configuration fields",
                    "missing_fields": missing_fields
                }
            )
            return {
                "status": "error",
                "is_valid": False,
                "message": f"Missing required fields: {', '.join(missing_fields)}",
                "missing_fields": missing_fields
            }
        
        self.logger.log_operation(
            "validate_config",
            "success",
            {"message": "Configuration valid"}
        )
        return {
            "status": "success",
            "is_valid": True,
            "message": "Configuration is valid"
        }
    
    def get_operation_logs(self, limit: int = 50) -> List[Dict]:
        """Get recent operation logs"""
        return self.logger.get_operation_history(limit)
    
    def _track_request(self, success: bool = True, data_count: int = 0):
        """Track request metrics"""
        self.total_requests += 1
        if not success:
            self.failed_requests += 1
        self.total_data_fetched += data_count
        self.last_request_time = datetime.now()
    
    def _update_rate_limit(self, remaining: Optional[int], reset_time: Optional[datetime]):
        """Update rate limit information"""
        self.rate_limit_remaining = remaining
        self.rate_limit_reset = reset_time
        
        if remaining is not None and remaining == 0:
            self.status = ConnectionStatus.RATE_LIMITED
            self.logger.log_operation(
                "rate_limit",
                "warning",
                {
                    "message": "Rate limit reached",
                    "reset_time": reset_time.isoformat() if reset_time else "Unknown"
                }
            )


# ============================================
# CONNECTOR EXCEPTIONS
# ============================================

class ConnectorException(Exception):
    """Base exception for connector errors"""
    pass


class ConnectionFailedException(ConnectorException):
    """Raised when connection fails"""
    pass


class AuthenticationFailedException(ConnectorException):
    """Raised when authentication fails"""
    pass


class DataFetchException(ConnectorException):
    """Raised when data fetch fails"""
    pass


class RateLimitException(ConnectorException):
    """Raised when rate limit is exceeded"""
    pass


class ValidationException(ConnectorException):
    """Raised when validation fails"""
    pass
