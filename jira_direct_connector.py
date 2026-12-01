"""
Direct Jira API Connector
Fetches live data directly from Jira Cloud/Server REST API
No indexing required - always shows latest data
"""

import requests
from typing import List, Dict, Optional, Any
from datetime import datetime
import base64
import json


class JiraConnector:
    """Direct Jira API connector for real-time data retrieval"""
    
    def __init__(self, jira_url: str, email: str, api_token: str):
        """
        Initialize Jira connector
        
        Args:
            jira_url: Jira instance URL (e.g., https://yourcompany.atlassian.net)
            email: Your Jira account email
            api_token: Jira API token (generate from account settings)
        """
        self.jira_url = jira_url.rstrip('/')
        self.email = email
        self.api_token = api_token
        self.session = requests.Session()
        
        # Set up authentication
        auth_string = f"{email}:{api_token}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        
        self.session.headers.update({
            'Authorization': f'Basic {auth_b64}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test connection to Jira
        
        Returns:
            Dict with connection status
        """
        try:
            # Test by getting current user info
            url = f"{self.jira_url}/rest/api/3/myself"
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                user_info = response.json()
                return {
                    "status": "success",
                    "message": "Successfully connected to Jira",
                    "user": user_info.get('displayName', 'Unknown'),
                    "email": user_info.get('emailAddress', self.email),
                    "account_id": user_info.get('accountId', 'N/A')
                }
            elif response.status_code == 401:
                return {
                    "status": "error",
                    "message": "Authentication failed",
                    "details": "Invalid email or API token. Please check your credentials."
                }
            elif response.status_code == 403:
                return {
                    "status": "error",
                    "message": "Access forbidden",
                    "details": "Your account doesn't have permission to access Jira API."
                }
            else:
                return {
                    "status": "error",
                    "message": f"Connection failed: HTTP {response.status_code}",
                    "details": response.text
                }
        except requests.exceptions.ConnectionError:
            return {
                "status": "error",
                "message": "Cannot reach Jira server",
                "details": f"Check if {self.jira_url} is accessible and correct."
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "Connection test failed",
                "details": str(e)
            }
    
    def get_projects(self) -> List[Dict[str, Any]]:
        """
        Get all accessible projects
        
        Returns:
            List of projects
        """
        try:
            url = f"{self.jira_url}/rest/api/3/project"
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                projects = response.json()
                return [{
                    'key': p.get('key'),
                    'name': p.get('name'),
                    'id': p.get('id'),
                    'style': p.get('style', 'Unknown'),
                    'lead': p.get('lead', {}).get('displayName', 'Unknown')
                } for p in projects]
            else:
                return []
        except Exception as e:
            print(f"Error getting projects: {str(e)}")
            return []
    
    def get_issues(
        self,
        project_key: Optional[str] = None,
        jql: Optional[str] = None,
        max_results: int = 50,
        start_at: int = 0
    ) -> Dict[str, Any]:
        """
        Get issues using JQL (Jira Query Language)
        
        Args:
            project_key: Filter by project key (e.g., 'KAN', 'PROJ')
            jql: Custom JQL query
            max_results: Maximum number of results
            start_at: Pagination offset
            
        Returns:
            Dict with issues and metadata
        """
        try:
            # Use the new /rest/api/3/search/jql endpoint (old /search endpoint deprecated with HTTP 410)
            url = f"{self.jira_url}/rest/api/3/search/jql"
            
            # Build JQL query
            if jql:
                query = jql
            elif project_key:
                query = f"project = {project_key} ORDER BY updated DESC"
            else:
                # Get first accessible project to avoid "unbounded" query error
                projects = self.get_projects()
                if projects:
                    project_keys = [p['key'] for p in projects[:5]]  # Use first 5 projects
                    projects_str = ", ".join(project_keys)
                    query = f"project IN ({projects_str}) ORDER BY updated DESC"
                else:
                    # Fallback if no projects found
                    query = "ORDER BY created DESC"
            
            # Step 1: Get issue IDs from search/jql endpoint
            import urllib.parse
            jql_encoded = urllib.parse.quote(query)
            search_url = f"{url}?jql={jql_encoded}&maxResults={max_results}"
            
            response = self.session.get(search_url, timeout=30)
            
            if response.status_code != 200:
                return {
                    "status": "error",
                    "message": f"Failed to search issues: HTTP {response.status_code}",
                    "details": response.text
                }
            
            search_data = response.json()
            issue_ids = [issue['id'] for issue in search_data.get('issues', [])]
            
            if not issue_ids:
                return {
                    "status": "success",
                    "total": 0,
                    "max_results": max_results,
                    "start_at": start_at,
                    "issues": []
                }
            
            # Step 2: Fetch full details for each issue
            issues = []
            for issue_id in issue_ids:
                try:
                    issue_response = self.session.get(
                        f"{self.jira_url}/rest/api/3/issue/{issue_id}",
                        timeout=10
                    )
                    if issue_response.status_code == 200:
                        issue_data = issue_response.json()
                        fields = issue_data.get('fields', {})
                        issues.append({
                            'key': issue_data.get('key'),
                            'id': issue_data.get('id'),
                            'summary': fields.get('summary', 'No summary'),
                            'description': str(fields.get('description', 'No description'))[:500] if fields.get('description') else 'No description',
                            'status': fields.get('status', {}).get('name', 'Unknown'),
                            'issue_type': fields.get('issuetype', {}).get('name', 'Unknown'),
                            'priority': fields.get('priority', {}).get('name', 'Medium'),
                            'assignee': fields.get('assignee', {}).get('displayName', 'Unassigned') if fields.get('assignee') else 'Unassigned',
                            'reporter': fields.get('reporter', {}).get('displayName', 'Unknown') if fields.get('reporter') else 'Unknown',
                            'created': fields.get('created', ''),
                            'updated': fields.get('updated', ''),
                            'labels': fields.get('labels', []),
                            'project_key': fields.get('project', {}).get('key', ''),
                            'project_name': fields.get('project', {}).get('name', ''),
                            'url': f"{self.jira_url}/browse/{issue_data.get('key')}"
                        })
                except Exception as e:
                    print(f"Error fetching issue {issue_id}: {str(e)}")
                    continue
            
            return {
                "status": "success",
                "total": len(issues),
                "max_results": max_results,
                "start_at": start_at,
                "issues": issues
            }
        except Exception as e:
            return {
                "status": "error",
                "message": "Failed to fetch issues",
                "details": str(e)
            }
    
    def get_issue(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """
        Get a single issue by key
        
        Args:
            issue_key: Issue key (e.g., 'KAN-4')
            
        Returns:
            Issue details or None
        """
        try:
            url = f"{self.jira_url}/rest/api/3/issue/{issue_key}"
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                issue = response.json()
                fields = issue.get('fields', {})
                
                return {
                    'key': issue.get('key'),
                    'id': issue.get('id'),
                    'summary': fields.get('summary'),
                    'description': fields.get('description'),
                    'status': fields.get('status', {}).get('name'),
                    'issue_type': fields.get('issuetype', {}).get('name'),
                    'priority': fields.get('priority', {}).get('name'),
                    'assignee': fields.get('assignee', {}).get('displayName') if fields.get('assignee') else 'Unassigned',
                    'reporter': fields.get('reporter', {}).get('displayName') if fields.get('reporter') else 'Unknown',
                    'created': fields.get('created'),
                    'updated': fields.get('updated'),
                    'labels': fields.get('labels', []),
                    'project_key': fields.get('project', {}).get('key'),
                    'url': f"{self.jira_url}/browse/{issue.get('key')}"
                }
            else:
                return None
        except Exception as e:
            print(f"Error getting issue {issue_key}: {str(e)}")
            return None
    
    def search_issues(self, search_text: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """
        Search issues by text
        
        Args:
            search_text: Text to search for
            max_results: Maximum number of results
            
        Returns:
            List of matching issues
        """
        try:
            # Search in summary, description, and comments
            jql = f'text ~ "{search_text}" ORDER BY updated DESC'
            result = self.get_issues(jql=jql, max_results=max_results)
            
            if result.get('status') == 'success':
                return result.get('issues', [])
            else:
                return []
        except Exception as e:
            print(f"Search error: {str(e)}")
            return []
    
    def get_issues_by_status(self, status: str, project_key: Optional[str] = None, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Get issues by status
        
        Args:
            status: Status name (e.g., 'To Do', 'In Progress', 'Done')
            project_key: Optional project filter
            max_results: Maximum results
            
        Returns:
            List of issues
        """
        if project_key:
            jql = f'project = {project_key} AND status = "{status}" ORDER BY updated DESC'
        else:
            jql = f'status = "{status}" ORDER BY updated DESC'
        
        result = self.get_issues(jql=jql, max_results=max_results)
        
        if result.get('status') == 'success':
            return result.get('issues', [])
        else:
            return []
    
    def get_my_issues(self, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Get issues assigned to current user
        
        Args:
            max_results: Maximum results
            
        Returns:
            List of issues
        """
        jql = 'assignee = currentUser() ORDER BY updated DESC'
        result = self.get_issues(jql=jql, max_results=max_results)
        
        if result.get('status') == 'success':
            return result.get('issues', [])
        else:
            return []
    
    def get_board_issues(self, board_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get issues from a specific board
        
        Args:
            board_id: Board ID (if None, gets first accessible board)
            
        Returns:
            List of issues
        """
        try:
            # If no board ID, get first board
            if board_id is None:
                boards_url = f"{self.jira_url}/rest/agile/1.0/board"
                boards_response = self.session.get(boards_url, timeout=30)
                
                if boards_response.status_code == 200:
                    boards = boards_response.json().get('values', [])
                    if boards:
                        board_id = boards[0]['id']
                    else:
                        return []
            
            # Get issues from board
            url = f"{self.jira_url}/rest/agile/1.0/board/{board_id}/issue"
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                issues = []
                
                for issue in data.get('issues', []):
                    fields = issue.get('fields', {})
                    issues.append({
                        'key': issue.get('key'),
                        'summary': fields.get('summary'),
                        'status': fields.get('status', {}).get('name'),
                        'issue_type': fields.get('issuetype', {}).get('name'),
                        'assignee': fields.get('assignee', {}).get('displayName') if fields.get('assignee') else 'Unassigned',
                        'url': f"{self.jira_url}/browse/{issue.get('key')}"
                    })
                
                return issues
            else:
                return []
        except Exception as e:
            print(f"Error getting board issues: {str(e)}")
            return []


# Helper function to create connector from config
def create_jira_connector(config: Dict[str, str]) -> JiraConnector:
    """Create Jira connector from configuration dict"""
    return JiraConnector(
        jira_url=config['jira_url'],
        email=config['email'],
        api_token=config['api_token']
    )
