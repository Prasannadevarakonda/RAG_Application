"""
Enhanced SharePoint Connector with Unified Architecture
Implements BaseConnector interface with retry, logging, and error handling
"""

from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.client_credential import ClientCredential
from office365.runtime.client_request_exception import ClientRequestException
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime
import time

from base_connector import (
    BaseConnector,
    DataSourceType,
    ConnectionStatus,
    retry_with_backoff,
    ConnectionFailedException,
    AuthenticationFailedException,
    DataFetchException
)


class SharePointConnectorV2(BaseConnector):
    """
    Enhanced SharePoint connector with unified interface
    Supports Office365-REST-Python-Client for SharePoint operations
    """
    
    def __init__(self, connector_type: DataSourceType, config: Dict[str, Any]):
        """
        Initialize SharePoint connector
        
        Config should include:
            - site_url: SharePoint site URL
            - tenant_id: Azure AD tenant ID
            - client_id: Azure AD app client ID
            - client_secret: Azure AD app client secret
            - library_name: Document library name (default: "Documents")
        """
        super().__init__(connector_type, config)
        
        # Validate required config
        validation = self.validate_config([
            'site_url', 'tenant_id', 'client_id', 'client_secret'
        ])
        
        if not validation['is_valid']:
            raise ValueError(f"Invalid config: {validation['message']}")
        
        self.site_url = config['site_url']
        self.tenant_id = config['tenant_id']
        self.client_id = config['client_id']
        self.client_secret = config['client_secret']
        self.library_name = config.get('library_name', 'Documents')
        
        self.context = None
        self.web_title = None
    
    @retry_with_backoff(max_attempts=3, initial_delay=2.0, exceptions=(ClientRequestException, ConnectionError))
    def connect(self) -> Dict[str, Any]:
        """
        Establish connection to SharePoint site
        
        Returns:
            Dict with connection result
        """
        self.logger.log_operation("connect", "info", {"message": "Connecting to SharePoint..."})
        self.status = ConnectionStatus.CONNECTING
        
        start_time = time.time()
        
        try:
            # Create credentials
            credentials = ClientCredential(self.client_id, self.client_secret)
            
            # Create context with optimized timeout
            self.context = ClientContext(self.site_url).with_credentials(credentials)
            # Set shorter timeout for faster failure detection
            self.context.pending_request().beforeExecute += lambda r: setattr(r, 'timeout', 8)
            
            # Test connection by loading web properties
            web = self.context.web
            self.context.load(web)
            self.context.execute_query()
            
            self.web_title = web.properties.get('Title', 'Unknown')
            self.status = ConnectionStatus.CONNECTED
            self.connection_time = datetime.now()
            
            duration = time.time() - start_time
            
            self.logger.log_operation(
                "connect",
                "success",
                {
                    "message": f"Connected to SharePoint site: {self.web_title}",
                    "site_url": self.site_url,
                    "duration_seconds": round(duration, 2)
                }
            )
            
            return {
                "status": "success",
                "message": f"Successfully connected to {self.web_title}",
                "details": {
                    "site_title": self.web_title,
                    "site_url": self.site_url,
                    "connection_time": self.connection_time.isoformat(),
                    "duration_seconds": round(duration, 2)
                }
            }
        
        except ClientRequestException as e:
            self.status = ConnectionStatus.ERROR
            error_msg = str(e)
            
            # Provide specific error guidance
            if "403" in error_msg or "Forbidden" in error_msg:
                guidance = {
                    "error": "Access Denied (403)",
                    "message": "App lacks site-level permissions",
                    "troubleshooting": [
                        "Check Azure AD app has Sites.Read.All permission",
                        "Grant site permissions via appinv.aspx",
                        "Wait 2-5 minutes after granting permissions",
                        "See SHAREPOINT_403_FIX.md for complete guide"
                    ]
                }
            elif "401" in error_msg or "Unauthorized" in error_msg:
                guidance = {
                    "error": "Authentication Failed (401)",
                    "message": "Invalid credentials",
                    "troubleshooting": [
                        "Verify tenant_id is correct",
                        "Verify client_id is correct",
                        "Verify client_secret is valid and not expired",
                        "Regenerate client secret if needed"
                    ]
                }
            else:
                guidance = {
                    "error": "Connection Failed",
                    "message": error_msg,
                    "troubleshooting": [
                        "Check if site_url is correct and accessible",
                        "Verify network connectivity",
                        "Check if SharePoint site exists"
                    ]
                }
            
            self.logger.log_operation("connect", "error", guidance)
            
            raise ConnectionFailedException(
                f"SharePoint connection failed: {guidance['error']}. {guidance['message']}"
            )
        
        except Exception as e:
            self.status = ConnectionStatus.ERROR
            self.logger.log_operation(
                "connect",
                "error",
                {"error": str(e), "type": type(e).__name__}
            )
            raise ConnectionFailedException(f"Unexpected error during connection: {str(e)}")
    
    def validate_connection(self) -> Dict[str, Any]:
        """
        Validate existing connection
        
        Returns:
            Dict with validation result
        """
        if not self.context:
            return {
                "status": "error",
                "is_valid": False,
                "message": "No active connection. Call connect() first."
            }
        
        try:
            # Try to access web properties
            web = self.context.web
            self.context.load(web)
            self.context.execute_query()
            
            self.logger.log_operation(
                "validate_connection",
                "success",
                {"message": "Connection is valid"}
            )
            
            return {
                "status": "success",
                "is_valid": True,
                "message": "Connection is active and valid",
                "details": {
                    "site_title": web.properties.get('Title'),
                    "last_validated": datetime.now().isoformat()
                }
            }
        
        except Exception as e:
            self.status = ConnectionStatus.ERROR
            self.logger.log_operation(
                "validate_connection",
                "error",
                {"error": str(e)}
            )
            
            return {
                "status": "error",
                "is_valid": False,
                "message": f"Connection validation failed: {str(e)}"
            }
    
    @retry_with_backoff(max_attempts=2, initial_delay=1.0)
    def fetch_data(
        self,
        query: Optional[str] = None,
        filters: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Fetch documents from SharePoint library
        
        Args:
            query: Search query (not implemented yet)
            filters: Additional filters
                - library_name: Override default library
                - max_results: Limit number of results
            **kwargs: Additional parameters
        
        Returns:
            Dict with fetch result including raw documents
        """
        if not self.context:
            raise DataFetchException("Not connected. Call connect() first.")
        
        library = filters.get('library_name') if filters else None
        library = library or self.library_name
        max_results = filters.get('max_results', 1000) if filters else 1000
        
        self.logger.log_operation(
            "fetch_data",
            "info",
            {"message": f"Fetching documents from library: {library}"}
        )
        
        start_time = time.time()
        
        try:
            # Get document library
            doc_library = self.context.web.lists.get_by_title(library)
            items = doc_library.items
            self.context.load(items)
            self.context.execute_query()
            
            # Extract document data
            documents = []
            for item in items:
                doc_data = {
                    'id': item.properties.get('Id'),
                    'title': item.properties.get('Title', 'Untitled'),
                    'name': item.properties.get('FileLeafRef', 'Unknown'),
                    'file_type': item.properties.get('File_x0020_Type', ''),
                    'size': item.properties.get('File_x0020_Size', 0),
                    'created': item.properties.get('Created'),
                    'modified': item.properties.get('Modified'),
                    'created_by': item.properties.get('Author', {}).get('Title', 'Unknown'),
                    'modified_by': item.properties.get('Editor', {}).get('Title', 'Unknown'),
                    'url': f"{self.site_url}/{library}/{item.properties.get('FileLeafRef', '')}",
                    'server_relative_url': item.properties.get('FileRef', '')
                }
                documents.append(doc_data)
                
                if len(documents) >= max_results:
                    break
            
            duration = time.time() - start_time
            
            self.logger.log_operation(
                "fetch_data",
                "success",
                {
                    "message": f"Fetched {len(documents)} documents",
                    "library": library,
                    "duration_seconds": round(duration, 2)
                }
            )
            
            self._track_request(success=True, data_count=len(documents))
            
            return {
                "status": "success",
                "data": documents,
                "count": len(documents),
                "metadata": {
                    "library": library,
                    "fetch_time": datetime.now().isoformat(),
                    "duration_seconds": round(duration, 2),
                    "has_more": len(documents) >= max_results
                }
            }
        
        except Exception as e:
            self._track_request(success=False)
            self.logger.log_operation(
                "fetch_data",
                "error",
                {"error": str(e), "library": library}
            )
            raise DataFetchException(f"Failed to fetch documents: {str(e)}")
    
    def transform_data(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """
        Transform SharePoint documents to unified format
        
        Args:
            raw_data: Raw document data from SharePoint
        
        Returns:
            List of transformed documents
        """
        self.logger.log_operation(
            "transform_data",
            "info",
            {"message": f"Transforming {len(raw_data)} documents"}
        )
        
        transformed = []
        
        for doc in raw_data:
            transformed_doc = {
                "id": f"sharepoint_{doc.get('id')}",
                "title": doc.get('title') or doc.get('name', 'Untitled'),
                "content": f"{doc.get('title', '')} {doc.get('name', '')}",  # Will be enhanced with file content
                "source": self.web_title or "SharePoint",
                "source_type": "sharepoint",
                "url": doc.get('url', ''),
                "metadata": {
                    "file_name": doc.get('name'),
                    "file_type": doc.get('file_type'),
                    "file_size": doc.get('size'),
                    "author": doc.get('created_by'),
                    "last_modified_by": doc.get('modified_by'),
                    "library": self.library_name
                },
                "created_at": doc.get('created'),
                "updated_at": doc.get('modified')
            }
            transformed.append(transformed_doc)
        
        self.logger.log_transformation(len(raw_data), len(transformed), "sharepoint_to_unified")
        
        return transformed
    
    def download_file(self, server_relative_url: str, local_path: str) -> bool:
        """
        Download a file from SharePoint
        
        Args:
            server_relative_url: Server-relative URL of the file
            local_path: Local path to save the file
        
        Returns:
            True if successful, False otherwise
        """
        if not self.context:
            self.logger.log_operation(
                "download_file",
                "error",
                {"error": "Not connected"}
            )
            return False
        
        try:
            file = self.context.web.get_file_by_server_relative_url(server_relative_url)
            with open(local_path, "wb") as local_file:
                file.download(local_file)
                self.context.execute_query()
            
            self.logger.log_operation(
                "download_file",
                "success",
                {"message": f"Downloaded file to {local_path}"}
            )
            return True
        
        except Exception as e:
            self.logger.log_operation(
                "download_file",
                "error",
                {"error": str(e), "file": server_relative_url}
            )
            return False
