"""
Enhanced Jira Connector with Unified Architecture
Implements BaseConnector interface with comprehensive API support
"""

import requests
import base64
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
    DataFetchException,
    RateLimitException
)


class JiraConnectorV2(BaseConnector):
    """
    Enhanced Jira connector with unified interface
    Supports Jira Cloud/Server REST API v3
    """
    
    def __init__(self, connector_type: DataSourceType, config: Dict[str, Any]):
        """
        Initialize Jira connector
        
        Config should include:
            - jira_url: Jira instance URL
            - email: User email (for Cloud)
            - api_token: API token
            - username: Username (for Server, optional)
        """
        super().__init__(connector_type, config)
        
        # Validate config
        validation = self.validate_config(['jira_url', 'email', 'api_token'])
        if not validation['is_valid']:
            raise ValueError(f"Invalid config: {validation['message']}")
        
        self.jira_url = config['jira_url'].rstrip('/')
        self.email = config['email']
        self.api_token = config['api_token']
        
        # Setup session with authentication
        self.session = requests.Session()
        auth_string = f"{self.email}:{self.api_token}"
        auth_b64 = base64.b64encode(auth_string.encode('ascii')).decode('ascii')
        
        self.session.headers.update({
            'Authorization': f'Basic {auth_b64}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        self.user_info = None
    
    @retry_with_backoff(max_attempts=3, initial_delay=1.0)
    def connect(self) -> Dict[str, Any]:
        """
        Establish connection to Jira and validate credentials
        
        Returns:
            Dict with connection result
        """
        self.logger.log_operation("connect", "info", {"message": "Connecting to Jira..."})
        self.status = ConnectionStatus.CONNECTING
        
        start_time = time.time()
        
        try:
            # Test connection by getting current user info
            url = f"{self.jira_url}/rest/api/3/myself"
            
            self.logger.log_api_request("GET", url, self.session.headers)
            
            response = self.session.get(url, timeout=8)  # ⚡ Reduced from 15s to 8s
            duration = time.time() - start_time
            
            self.logger.log_api_response(response.status_code, None, duration)
            
            if response.status_code == 200:
                self.user_info = response.json()
                self.status = ConnectionStatus.CONNECTED
                self.connection_time = datetime.now()
                
                self.logger.log_operation(
                    "connect",
                    "success",
                    {
                        "message": f"Connected as {self.user_info.get('displayName')}",
                        "user": self.user_info.get('displayName'),
                        "email": self.user_info.get('emailAddress'),
                        "duration_seconds": round(duration, 2)
                    }
                )
                
                return {
                    "status": "success",
                    "message": f"Successfully connected to Jira as {self.user_info.get('displayName')}",
                    "details": {
                        "user": self.user_info.get('displayName'),
                        "email": self.user_info.get('emailAddress'),
                        "account_id": self.user_info.get('accountId'),
                        "jira_url": self.jira_url,
                        "connection_time": self.connection_time.isoformat()
                    }
                }
            
            elif response.status_code == 401:
                self.status = ConnectionStatus.ERROR
                error_details = {
                    "error": "Authentication Failed (401)",
                    "message": "Invalid email or API token",
                    "troubleshooting": [
                        "Verify email address is correct",
                        "Regenerate API token from Jira account settings",
                        "Ensure API token hasn't expired"
                    ]
                }
                self.logger.log_operation("connect", "error", error_details)
                raise AuthenticationFailedException("Invalid Jira credentials")
            
            elif response.status_code == 403:
                self.status = ConnectionStatus.ERROR
                error_details = {
                    "error": "Access Forbidden (403)",
                    "message": "Account lacks API access permission",
                    "troubleshooting": [
                        "Check account has permission to use Jira API",
                        "Verify Jira instance allows API access"
                    ]
                }
                self.logger.log_operation("connect", "error", error_details)
                raise AuthenticationFailedException("Jira access forbidden")
            
            else:
                self.status = ConnectionStatus.ERROR
                raise ConnectionFailedException(f"Jira connection failed: HTTP {response.status_code}")
        
        except requests.exceptions.ConnectionError:
            self.status = ConnectionStatus.ERROR
            self.logger.log_operation(
                "connect",
                "error",
                {"error": f"Cannot reach Jira server at {self.jira_url}"}
            )
            raise ConnectionFailedException(f"Cannot reach Jira at {self.jira_url}")
        
        except (AuthenticationFailedException, ConnectionFailedException):
            raise
        
        except Exception as e:
            self.status = ConnectionStatus.ERROR
            self.logger.log_operation("connect", "error", {"error": str(e)})
            raise ConnectionFailedException(f"Unexpected error: {str(e)}")
    
    def validate_connection(self) -> Dict[str, Any]:
        """
        Validate existing connection
        
        Returns:
            Dict with validation result
        """
        if self.status != ConnectionStatus.CONNECTED:
            return {
                "status": "error",
                "is_valid": False,
                "message": "Not connected. Call connect() first."
            }
        
        try:
            # Quick API call to validate connection
            url = f"{self.jira_url}/rest/api/3/serverInfo"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                server_info = response.json()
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
                        "server_title": server_info.get('serverTitle'),
                        "version": server_info.get('version'),
                        "last_validated": datetime.now().isoformat()
                    }
                }
            else:
                self.status = ConnectionStatus.ERROR
                return {
                    "status": "error",
                    "is_valid": False,
                    "message": f"Validation failed: HTTP {response.status_code}"
                }
        
        except Exception as e:
            self.status = ConnectionStatus.ERROR
            self.logger.log_operation("validate_connection", "error", {"error": str(e)})
            return {
                "status": "error",
                "is_valid": False,
                "message": f"Validation failed: {str(e)}"
            }
    
    @retry_with_backoff(max_attempts=2, initial_delay=1.5)
    def fetch_data(
        self,
        query: Optional[str] = None,
        filters: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Fetch issues from Jira
        
        Args:
            query: JQL query or search text
            filters: Additional filters
                - project_key: Project key (e.g., "KAN")
                - status: Issue status
                - issue_type: Issue type
                - max_results: Limit results (default: 50)
                - start_at: Pagination start (default: 0)
            **kwargs: Additional parameters
        
        Returns:
            Dict with fetch result including raw issues
        """
        if self.status != ConnectionStatus.CONNECTED:
            raise DataFetchException("Not connected. Call connect() first.")
        
        # Build JQL query
        jql_parts = []
        
        if filters:
            if filters.get('project_key'):
                jql_parts.append(f"project = {filters['project_key']}")
            if filters.get('status'):
                jql_parts.append(f"status = '{filters['status']}'")
            if filters.get('issue_type'):
                jql_parts.append(f"issuetype = '{filters['issue_type']}'")
        
        if query:
            # Text search in summary, description, comments
            jql_parts.append(f'text ~ "{query}"')
        
        jql = " AND ".join(jql_parts) if jql_parts else ""
        
        max_results = filters.get('max_results', 10) if filters else 10  # Reduced default for faster loading
        start_at = filters.get('start_at', 0) if filters else 0
        
        self.logger.log_operation(
            "fetch_data",
            "info",
            {"message": f"Fetching issues with JQL: {jql or '(all issues)'}"}
        )
        
        start_time = time.time()
        
        try:
            url = f"{self.jira_url}/rest/api/3/search"
            
            payload = {
                "jql": jql,
                "maxResults": max_results,
                "startAt": start_at,
                "fields": [
                    "summary", "description", "status", "priority", "issuetype",
                    "assignee", "reporter", "created", "updated", "project",
                    "labels", "components", "fixVersions", "comment"
                ]
            }
            
            self.logger.log_api_request("POST", url, self.session.headers, payload)
            
            response = self.session.post(url, json=payload, timeout=15)
            duration = time.time() - start_time
            
            # Check rate limiting
            if 'X-RateLimit-Remaining' in response.headers:
                remaining = int(response.headers['X-RateLimit-Remaining'])
                self._update_rate_limit(remaining, None)
            
            self.logger.log_api_response(response.status_code, None, duration)
            
            if response.status_code == 200:
                data = response.json()
                issues = data.get('issues', [])
                
                self.logger.log_operation(
                    "fetch_data",
                    "success",
                    {
                        "message": f"Fetched {len(issues)} issues",
                        "total": data.get('total'),
                        "duration_seconds": round(duration, 2)
                    }
                )
                
                self._track_request(success=True, data_count=len(issues))
                
                return {
                    "status": "success",
                    "data": issues,
                    "count": len(issues),
                    "metadata": {
                        "total": data.get('total'),
                        "start_at": start_at,
                        "max_results": max_results,
                        "jql": jql,
                        "fetch_time": datetime.now().isoformat(),
                        "duration_seconds": round(duration, 2)
                    }
                }
            
            elif response.status_code == 429:
                self._track_request(success=False)
                raise RateLimitException("Jira rate limit exceeded")
            
            else:
                self._track_request(success=False)
                raise DataFetchException(f"Failed to fetch issues: HTTP {response.status_code}")
        
        except RateLimitException:
            raise
        except Exception as e:
            self._track_request(success=False)
            self.logger.log_operation("fetch_data", "error", {"error": str(e)})
            raise DataFetchException(f"Failed to fetch issues: {str(e)}")
    
    def transform_data(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """
        Transform Jira issues to unified format
        
        Args:
            raw_data: Raw issue data from Jira
        
        Returns:
            List of transformed documents
        """
        self.logger.log_operation(
            "transform_data",
            "info",
            {"message": f"Transforming {len(raw_data)} issues"}
        )
        
        transformed = []
        
        for issue in raw_data:
            fields = issue.get('fields', {})
            
            # Extract description
            description = fields.get('description', '')
            if isinstance(description, dict):
                # For Atlassian Document Format
                description = self._extract_adf_text(description)
            
            # Extract comments
            comments_data = fields.get('comment', {}).get('comments', [])
            comments = [
                comment.get('body', '') for comment in comments_data
            ]
            comments_text = ' '.join(comments)
            
            # Build content
            content = f"{fields.get('summary', '')} {description} {comments_text}"
            
            transformed_doc = {
                "id": f"jira_{issue.get('key')}",
                "title": f"[{issue.get('key')}] {fields.get('summary', 'No summary')}",
                "content": content,
                "source": fields.get('project', {}).get('name', 'Jira'),
                "source_type": "jira",
                "url": f"{self.jira_url}/browse/{issue.get('key')}",
                "metadata": {
                    "issue_key": issue.get('key'),
                    "project": fields.get('project', {}).get('key'),
                    "status": fields.get('status', {}).get('name'),
                    "priority": fields.get('priority', {}).get('name'),
                    "issue_type": fields.get('issuetype', {}).get('name'),
                    "assignee": fields.get('assignee', {}).get('displayName'),
                    "reporter": fields.get('reporter', {}).get('displayName'),
                    "labels": fields.get('labels', []),
                    "components": [c.get('name') for c in fields.get('components', [])]
                },
                "created_at": fields.get('created'),
                "updated_at": fields.get('updated')
            }
            transformed.append(transformed_doc)
        
        self.logger.log_transformation(len(raw_data), len(transformed), "jira_to_unified")
        
        return transformed
    
    def _extract_adf_text(self, adf_doc: Dict) -> str:
        """Extract plain text from Atlassian Document Format"""
        if not adf_doc:
            return ""
        
        text_parts = []
        
        def extract_content(node):
            if isinstance(node, dict):
                if node.get('type') == 'text':
                    text_parts.append(node.get('text', ''))
                if 'content' in node:
                    for child in node['content']:
                        extract_content(child)
            elif isinstance(node, list):
                for item in node:
                    extract_content(item)
        
        extract_content(adf_doc)
        return ' '.join(text_parts)
    
    def get_projects(self) -> List[Dict[str, Any]]:
        """Get all accessible projects"""
        try:
            url = f"{self.jira_url}/rest/api/3/project"
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                projects = response.json()
                self.logger.log_operation(
                    "get_projects",
                    "success",
                    {"message": f"Retrieved {len(projects)} projects"}
                )
                return projects
            
            return []
        except Exception as e:
            self.logger.log_operation("get_projects", "error", {"error": str(e)})
            return []
