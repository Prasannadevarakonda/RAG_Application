"""
Connector Factory and Health Check System
Manages all data source connectors with centralized monitoring
"""

from typing import Dict, List, Optional, Any, Type
from datetime import datetime
from base_connector import (
    BaseConnector,
    DataSourceType,
    ConnectionStatus,
    ConnectorException
)
import logging


# ============================================
# CONNECTOR FACTORY
# ============================================

class ConnectorFactory:
    """
    Factory for creating and managing data source connectors
    Implements singleton pattern to ensure centralized management
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConnectorFactory, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.connectors: Dict[str, BaseConnector] = {}
        self.connector_classes: Dict[DataSourceType, Type[BaseConnector]] = {}
        self.logger = logging.getLogger("RAG.ConnectorFactory")
        
        # Setup logging
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '[%(asctime)s] [%(levelname)s] [ConnectorFactory] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
    
    def register_connector_class(
        self,
        source_type: DataSourceType,
        connector_class: Type[BaseConnector]
    ):
        """
        Register a connector class for a data source type
        
        Args:
            source_type: Type of data source
            connector_class: Connector class (must inherit from BaseConnector)
        """
        if not issubclass(connector_class, BaseConnector):
            raise ValueError(f"Connector class must inherit from BaseConnector")
        
        self.connector_classes[source_type] = connector_class
        self.logger.info(f"✅ Registered connector class for {source_type.value}")
    
    def create_connector(
        self,
        connector_id: str,
        source_type: DataSourceType,
        config: Dict[str, Any]
    ) -> BaseConnector:
        """
        Create a new connector instance
        
        Args:
            connector_id: Unique identifier for this connector instance
            source_type: Type of data source
            config: Configuration dictionary
        
        Returns:
            Connector instance
        
        Raises:
            ValueError: If connector class not registered
        """
        if source_type not in self.connector_classes:
            raise ValueError(
                f"No connector class registered for {source_type.value}. "
                f"Available types: {[t.value for t in self.connector_classes.keys()]}"
            )
        
        # Create connector instance
        connector_class = self.connector_classes[source_type]
        connector = connector_class(source_type, config)
        
        # Store in registry
        self.connectors[connector_id] = connector
        
        self.logger.info(
            f"✅ Created connector '{connector_id}' for {source_type.value}"
        )
        
        return connector
    
    def get_connector(self, connector_id: str) -> Optional[BaseConnector]:
        """
        Get an existing connector by ID
        
        Args:
            connector_id: Connector identifier
        
        Returns:
            Connector instance or None if not found
        """
        return self.connectors.get(connector_id)
    
    def list_connectors(self) -> List[Dict[str, Any]]:
        """
        List all registered connectors
        
        Returns:
            List of connector summaries
        """
        return [
            {
                "id": connector_id,
                "type": connector.connector_type.value,
                "status": connector.status.value,
                "connected": connector.status == ConnectionStatus.CONNECTED
            }
            for connector_id, connector in self.connectors.items()
        ]
    
    def remove_connector(self, connector_id: str) -> bool:
        """
        Remove a connector from registry
        
        Args:
            connector_id: Connector identifier
        
        Returns:
            True if removed, False if not found
        """
        if connector_id in self.connectors:
            connector = self.connectors[connector_id]
            connector.disconnect()
            del self.connectors[connector_id]
            self.logger.info(f"✅ Removed connector '{connector_id}'")
            return True
        return False
    
    def get_health_summary(self) -> Dict[str, Any]:
        """
        Get health summary for all connectors
        
        Returns:
            Dict with overall health status
        """
        total = len(self.connectors)
        connected = sum(
            1 for c in self.connectors.values()
            if c.status == ConnectionStatus.CONNECTED
        )
        error = sum(
            1 for c in self.connectors.values()
            if c.status == ConnectionStatus.ERROR
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "total_connectors": total,
            "connected": connected,
            "disconnected": total - connected - error,
            "error": error,
            "health_percentage": (connected / total * 100) if total > 0 else 0,
            "connectors": [
                {
                    "id": cid,
                    "type": c.connector_type.value,
                    "status": c.status.value,
                    "health": c.get_health_status()
                }
                for cid, c in self.connectors.items()
            ]
        }


# ============================================
# HEALTH CHECK SYSTEM
# ============================================

class HealthCheckService:
    """
    Service for monitoring connector health and performing checks
    """
    
    def __init__(self, connector_factory: ConnectorFactory):
        self.factory = connector_factory
        self.logger = logging.getLogger("RAG.HealthCheck")
        self.check_history: List[Dict[str, Any]] = []
        
        # Setup logging
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '[%(asctime)s] [%(levelname)s] [HealthCheck] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
    
    def check_connector(self, connector_id: str) -> Dict[str, Any]:
        """
        Perform health check on a specific connector
        
        Args:
            connector_id: Connector identifier
        
        Returns:
            Dict with health check results
        """
        connector = self.factory.get_connector(connector_id)
        
        if not connector:
            return {
                "connector_id": connector_id,
                "status": "not_found",
                "message": f"Connector '{connector_id}' not found",
                "timestamp": datetime.now().isoformat()
            }
        
        # Perform validation check
        try:
            validation_result = connector.validate_connection()
            health_status = connector.get_health_status()
            
            check_result = {
                "connector_id": connector_id,
                "connector_type": connector.connector_type.value,
                "status": "healthy" if validation_result.get("is_valid") else "unhealthy",
                "validation": validation_result,
                "health": health_status,
                "timestamp": datetime.now().isoformat()
            }
            
            # Store in history
            self.check_history.append(check_result)
            
            # Log result
            if check_result["status"] == "healthy":
                self.logger.info(f"✅ Connector '{connector_id}' is healthy")
            else:
                self.logger.warning(f"⚠️ Connector '{connector_id}' is unhealthy")
            
            return check_result
        
        except Exception as e:
            error_result = {
                "connector_id": connector_id,
                "status": "error",
                "message": f"Health check failed: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }
            self.check_history.append(error_result)
            self.logger.error(f"❌ Health check failed for '{connector_id}': {str(e)}")
            return error_result
    
    def check_all_connectors(self) -> Dict[str, Any]:
        """
        Perform health check on all connectors
        
        Returns:
            Dict with results for all connectors
        """
        results = []
        connector_ids = list(self.factory.connectors.keys())
        
        self.logger.info(f"🔍 Checking health of {len(connector_ids)} connectors...")
        
        for connector_id in connector_ids:
            result = self.check_connector(connector_id)
            results.append(result)
        
        # Calculate summary
        healthy_count = sum(1 for r in results if r["status"] == "healthy")
        unhealthy_count = sum(1 for r in results if r["status"] == "unhealthy")
        error_count = sum(1 for r in results if r["status"] == "error")
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "total_checked": len(results),
            "healthy": healthy_count,
            "unhealthy": unhealthy_count,
            "error": error_count,
            "health_percentage": (healthy_count / len(results) * 100) if results else 0,
            "results": results
        }
        
        self.logger.info(
            f"📊 Health check complete: "
            f"{healthy_count} healthy, {unhealthy_count} unhealthy, {error_count} errors"
        )
        
        return summary
    
    def get_connector_uptime(self, connector_id: str) -> Dict[str, Any]:
        """
        Get uptime statistics for a connector
        
        Args:
            connector_id: Connector identifier
        
        Returns:
            Dict with uptime statistics
        """
        connector = self.factory.get_connector(connector_id)
        
        if not connector:
            return {"error": "Connector not found"}
        
        if not connector.connection_time:
            return {
                "connector_id": connector_id,
                "is_connected": False,
                "uptime_seconds": 0,
                "message": "Connector has never been connected"
            }
        
        uptime = (datetime.now() - connector.connection_time).total_seconds()
        
        return {
            "connector_id": connector_id,
            "is_connected": connector.status == ConnectionStatus.CONNECTED,
            "connection_time": connector.connection_time.isoformat(),
            "uptime_seconds": uptime,
            "uptime_formatted": self._format_uptime(uptime)
        }
    
    def _format_uptime(self, seconds: float) -> str:
        """Format uptime in human-readable format"""
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        parts = []
        if days > 0:
            parts.append(f"{days}d")
        if hours > 0:
            parts.append(f"{hours}h")
        if minutes > 0:
            parts.append(f"{minutes}m")
        if secs > 0 or not parts:
            parts.append(f"{secs}s")
        
        return " ".join(parts)
    
    def get_check_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get recent health check history
        
        Args:
            limit: Maximum number of records to return
        
        Returns:
            List of health check results
        """
        return self.check_history[-limit:]
    
    def diagnose_connector(self, connector_id: str) -> Dict[str, Any]:
        """
        Perform comprehensive diagnosis of a connector
        
        Args:
            connector_id: Connector identifier
        
        Returns:
            Dict with diagnostic information
        """
        connector = self.factory.get_connector(connector_id)
        
        if not connector:
            return {"error": "Connector not found"}
        
        diagnosis = {
            "connector_id": connector_id,
            "connector_type": connector.connector_type.value,
            "timestamp": datetime.now().isoformat(),
            "status": connector.status.value,
            "health": connector.get_health_status(),
            "recent_operations": connector.get_operation_logs(limit=20),
            "recommendations": []
        }
        
        # Add recommendations based on status
        if connector.status == ConnectionStatus.ERROR:
            diagnosis["recommendations"].append(
                "Check recent operation logs for error details"
            )
            diagnosis["recommendations"].append(
                "Verify credentials and connection configuration"
            )
        
        if connector.status == ConnectionStatus.RATE_LIMITED:
            diagnosis["recommendations"].append(
                f"Wait until rate limit resets: {connector.rate_limit_reset}"
            )
            diagnosis["recommendations"].append(
                "Consider implementing request throttling"
            )
        
        if connector.failed_requests > connector.total_requests * 0.2:
            diagnosis["recommendations"].append(
                "High failure rate detected - check API endpoint health"
            )
        
        return diagnosis


# ============================================
# CONNECTOR COMPARISON UTILITY
# ============================================

class ConnectorComparator:
    """
    Utility for comparing connector implementations
    Helps debug why one connector works while another fails
    """
    
    def __init__(self, connector_factory: ConnectorFactory):
        self.factory = connector_factory
        self.logger = logging.getLogger("RAG.ConnectorComparator")
    
    def compare_connectors(
        self,
        connector_id_1: str,
        connector_id_2: str
    ) -> Dict[str, Any]:
        """
        Compare two connectors to identify differences
        
        Args:
            connector_id_1: First connector ID (e.g., working one)
            connector_id_2: Second connector ID (e.g., failing one)
        
        Returns:
            Dict with comparison results
        """
        c1 = self.factory.get_connector(connector_id_1)
        c2 = self.factory.get_connector(connector_id_2)
        
        if not c1 or not c2:
            return {"error": "One or both connectors not found"}
        
        comparison = {
            "connector_1": {
                "id": connector_id_1,
                "type": c1.connector_type.value,
                "status": c1.status.value,
                "health": c1.get_health_status()
            },
            "connector_2": {
                "id": connector_id_2,
                "type": c2.connector_type.value,
                "status": c2.status.value,
                "health": c2.get_health_status()
            },
            "differences": [],
            "similarities": []
        }
        
        # Compare status
        if c1.status != c2.status:
            comparison["differences"].append({
                "aspect": "connection_status",
                "connector_1": c1.status.value,
                "connector_2": c2.status.value
            })
        else:
            comparison["similarities"].append("connection_status")
        
        # Compare success rates
        sr1 = c1._calculate_success_rate()
        sr2 = c2._calculate_success_rate()
        
        if abs(sr1 - sr2) > 10:  # More than 10% difference
            comparison["differences"].append({
                "aspect": "success_rate",
                "connector_1": f"{sr1:.1f}%",
                "connector_2": f"{sr2:.1f}%"
            })
        
        # Compare request counts
        if c1.total_requests > 0 and c2.total_requests == 0:
            comparison["differences"].append({
                "aspect": "activity",
                "message": f"{connector_id_1} has {c1.total_requests} requests, {connector_id_2} has none"
            })
        
        return comparison
