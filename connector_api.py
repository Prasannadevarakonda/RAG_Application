"""
Unified Connector Management API
Provides REST API endpoints for managing all data source connectors
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from datetime import datetime

from connector_factory import ConnectorFactory, HealthCheckService, ConnectorComparator
from base_connector import DataSourceType
from sharepoint_connector_v2 import SharePointConnectorV2
from jira_connector_v2 import JiraConnectorV2


# ============================================
# PYDANTIC MODELS
# ============================================

class ConnectorConfigRequest(BaseModel):
    """Request model for creating/configuring connector"""
    connector_id: str
    source_type: str  # sharepoint, jira, azure_devops, etc.
    config: Dict[str, Any]


class ConnectorActionRequest(BaseModel):
    """Request model for connector actions"""
    connector_id: str


class DataFetchRequest(BaseModel):
    """Request model for fetching data"""
    connector_id: str
    query: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    transform: bool = True  # Whether to transform data to unified format


class ConnectorCompareRequest(BaseModel):
    """Request model for comparing connectors"""
    connector_id_1: str
    connector_id_2: str


# ============================================
# ROUTER SETUP
# ============================================

router = APIRouter(prefix="/api/connectors", tags=["connectors"])

# Initialize factory and services
factory = ConnectorFactory()
health_service = HealthCheckService(factory)
comparator = ConnectorComparator(factory)

# Register connector classes
factory.register_connector_class(DataSourceType.SHAREPOINT, SharePointConnectorV2)
factory.register_connector_class(DataSourceType.JIRA, JiraConnectorV2)
# Add more connector classes as they're implemented


# ============================================
# CONNECTOR MANAGEMENT ENDPOINTS
# ============================================

@router.post("/create")
async def create_connector(request: ConnectorConfigRequest):
    """
    Create a new connector instance
    
    Example request:
    ```json
    {
        "connector_id": "sharepoint_main",
        "source_type": "sharepoint",
        "config": {
            "site_url": "https://company.sharepoint.com/sites/TestingCoE",
            "tenant_id": "xxx",
            "client_id": "xxx",
            "client_secret": "xxx"
        }
    }
    ```
    """
    try:
        # Parse source type
        try:
            source_type = DataSourceType[request.source_type.upper()]
        except KeyError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid source_type. Must be one of: {[t.value for t in DataSourceType]}"
            )
        
        # Create connector
        connector = factory.create_connector(
            request.connector_id,
            source_type,
            request.config
        )
        
        return {
            "status": "success",
            "message": f"Connector '{request.connector_id}' created successfully",
            "connector_id": request.connector_id,
            "connector_type": source_type.value
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create connector: {str(e)}")


@router.post("/connect")
async def connect_connector(request: ConnectorActionRequest):
    """
    Establish connection for a connector
    
    Tests authentication and validates configuration
    """
    try:
        connector = factory.get_connector(request.connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        result = connector.connect()
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Connection failed: {str(e)}")


@router.post("/validate")
async def validate_connector(request: ConnectorActionRequest):
    """
    Validate existing connector connection
    """
    try:
        connector = factory.get_connector(request.connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        result = connector.validate_connection()
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@router.post("/fetch")
async def fetch_connector_data(request: DataFetchRequest):
    """
    Fetch data from a connector
    
    Example request:
    ```json
    {
        "connector_id": "jira_main",
        "query": "test",
        "filters": {
            "project_key": "KAN",
            "max_results": 20
        },
        "transform": true
    }
    ```
    """
    try:
        connector = factory.get_connector(request.connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        # Fetch raw data
        fetch_result = connector.fetch_data(
            query=request.query,
            filters=request.filters
        )
        
        if fetch_result["status"] != "success":
            raise HTTPException(status_code=500, detail=fetch_result.get("message", "Fetch failed"))
        
        # Transform if requested
        if request.transform:
            transformed_data = connector.transform_data(fetch_result["data"])
            return {
                "status": "success",
                "data": transformed_data,
                "count": len(transformed_data),
                "metadata": fetch_result["metadata"]
            }
        else:
            return fetch_result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data fetch failed: {str(e)}")


@router.post("/disconnect")
async def disconnect_connector(request: ConnectorActionRequest):
    """
    Disconnect a connector
    """
    try:
        connector = factory.get_connector(request.connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        result = connector.disconnect()
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Disconnect failed: {str(e)}")


@router.delete("/delete")
async def delete_connector(request: ConnectorActionRequest):
    """
    Delete a connector instance
    """
    try:
        success = factory.remove_connector(request.connector_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        return {
            "status": "success",
            "message": f"Connector '{request.connector_id}' deleted"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")


@router.get("/list")
async def list_connectors():
    """
    List all registered connectors
    """
    try:
        connectors = factory.list_connectors()
        return {
            "status": "success",
            "count": len(connectors),
            "connectors": connectors
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"List failed: {str(e)}")


@router.get("/{connector_id}/status")
async def get_connector_status(connector_id: str):
    """
    Get detailed status of a connector
    """
    try:
        connector = factory.get_connector(connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        health = connector.get_health_status()
        logs = connector.get_operation_logs(limit=10)
        
        return {
            "status": "success",
            "connector_id": connector_id,
            "health": health,
            "recent_logs": logs
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")


@router.get("/{connector_id}/logs")
async def get_connector_logs(connector_id: str, limit: int = 50):
    """
    Get operation logs for a connector
    """
    try:
        connector = factory.get_connector(connector_id)
        if not connector:
            raise HTTPException(status_code=404, detail="Connector not found")
        
        logs = connector.get_operation_logs(limit=limit)
        
        return {
            "status": "success",
            "connector_id": connector_id,
            "log_count": len(logs),
            "logs": logs
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Log retrieval failed: {str(e)}")


# ============================================
# HEALTH CHECK ENDPOINTS
# ============================================

@router.get("/health/summary")
async def get_health_summary():
    """
    Get health summary for all connectors
    """
    try:
        summary = factory.get_health_summary()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.post("/health/check")
async def check_connector_health(request: ConnectorActionRequest):
    """
    Perform health check on a specific connector
    """
    try:
        result = health_service.check_connector(request.connector_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.get("/health/check-all")
async def check_all_connectors_health():
    """
    Perform health check on all connectors
    """
    try:
        result = health_service.check_all_connectors()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.get("/{connector_id}/uptime")
async def get_connector_uptime(connector_id: str):
    """
    Get uptime statistics for a connector
    """
    try:
        result = health_service.get_connector_uptime(connector_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Uptime check failed: {str(e)}")


@router.get("/{connector_id}/diagnose")
async def diagnose_connector(connector_id: str):
    """
    Perform comprehensive diagnosis of a connector
    """
    try:
        result = health_service.diagnose_connector(connector_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnosis failed: {str(e)}")


# ============================================
# DEBUGGING & COMPARISON ENDPOINTS
# ============================================

@router.post("/compare")
async def compare_connectors(request: ConnectorCompareRequest):
    """
    Compare two connectors to identify differences
    
    Useful for debugging why one connector works while another fails
    """
    try:
        result = comparator.compare_connectors(
            request.connector_id_1,
            request.connector_id_2
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")


@router.get("/debug/factory-state")
async def get_factory_state():
    """
    Get internal state of connector factory (for debugging)
    """
    try:
        return {
            "status": "success",
            "registered_types": [t.value for t in factory.connector_classes.keys()],
            "active_connectors": list(factory.connectors.keys()),
            "total_connectors": len(factory.connectors)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Debug failed: {str(e)}")


# ============================================
# HELPER ENDPOINT
# ============================================

@router.get("/supported-types")
async def get_supported_types():
    """
    Get list of supported data source types
    """
    return {
        "status": "success",
        "supported_types": [
            {
                "type": t.value,
                "name": t.value.replace('_', ' ').title(),
                "implemented": t in factory.connector_classes
            }
            for t in DataSourceType
        ]
    }
