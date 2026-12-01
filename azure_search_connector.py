"""
Azure Cognitive Search Connector for RAG TestGen
Connects to Azure Search indexes for real data retrieval
"""

import json
import requests
from typing import List, Dict, Optional, Any
from datetime import datetime

class AzureSearchConnector:
    """Connector for Azure Cognitive Search"""
    
    def __init__(self, search_url: str, api_key: str, index_name: str):
        """
        Initialize Azure Search connector
        
        Args:
            search_url: Azure Search service URL (e.g., https://your-service.search.windows.net)
            api_key: Azure Search API key
            index_name: Name of the search index
        """
        self.search_url = search_url.rstrip('/')
        self.api_key = api_key
        self.index_name = index_name
        self.api_version = "2023-11-01"
        
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for Azure Search API requests"""
        return {
            "Content-Type": "application/json",
            "api-key": self.api_key
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test connection to Azure Search index
        
        Returns:
            Dict with connection status and details
        """
        try:
            url = f"{self.search_url}/indexes/{self.index_name}?api-version={self.api_version}"
            response = requests.get(url, headers=self._get_headers(), timeout=30)
            
            if response.status_code == 200:
                index_info = response.json()
                return {
                    "status": "success",
                    "message": "Successfully connected to Azure Search index",
                    "index_name": self.index_name,
                    "fields_count": len(index_info.get("fields", [])),
                    "fields": [field["name"] for field in index_info.get("fields", [])[:10]]
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to connect: HTTP {response.status_code}",
                    "details": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Connection error: {str(e)}",
                "details": str(e)
            }
    
    def search(self, query: str, top: int = 10, filter_expr: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search the Azure Search index
        
        Args:
            query: Search query string
            top: Number of results to return
            filter_expr: Optional OData filter expression
            
        Returns:
            List of search results
        """
        try:
            url = f"{self.search_url}/indexes/{self.index_name}/docs/search?api-version={self.api_version}"
            
            # Build search request body
            search_body = {
                "search": query,
                "top": top,
                "queryType": "simple",
                "searchMode": "all",
                "count": True
            }
            
            if filter_expr:
                search_body["filter"] = filter_expr
            
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=search_body,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("value", [])
            else:
                print(f"Search error: HTTP {response.status_code} - {response.text}")
                return []
                
        except Exception as e:
            print(f"Search exception: {str(e)}")
            return []
    
    def semantic_search(self, query: str, top: int = 10) -> List[Dict[str, Any]]:
        """
        Perform semantic search using Azure's semantic capabilities
        
        Args:
            query: Search query string
            top: Number of results to return
            
        Returns:
            List of semantically ranked search results
        """
        try:
            url = f"{self.search_url}/indexes/{self.index_name}/docs/search?api-version={self.api_version}"
            
            search_body = {
                "search": query,
                "top": top,
                "queryType": "semantic",
                "semanticConfiguration": "default",
                "count": True
            }
            
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=search_body,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("value", [])
            else:
                # Fallback to simple search if semantic not available
                return self.search(query, top)
                
        except Exception as e:
            print(f"Semantic search exception: {str(e)}")
            # Fallback to simple search
            return self.search(query, top)
    
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific document by ID
        
        Args:
            doc_id: Document ID
            
        Returns:
            Document data or None if not found
        """
        try:
            url = f"{self.search_url}/indexes/{self.index_name}/docs('{doc_id}')?api-version={self.api_version}"
            response = requests.get(url, headers=self._get_headers(), timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            print(f"Get document exception: {str(e)}")
            return None
    
    def get_index_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the index
        
        Returns:
            Dict with index statistics
        """
        try:
            # Get document count
            url = f"{self.search_url}/indexes/{self.index_name}/docs/$count?api-version={self.api_version}"
            response = requests.get(url, headers=self._get_headers(), timeout=30)
            
            if response.status_code == 200:
                doc_count = int(response.text)
                
                return {
                    "status": "success",
                    "document_count": doc_count,
                    "index_name": self.index_name,
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "message": "Failed to get index stats"
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Stats error: {str(e)}"
            }


# Jira-specific connector
class JiraSearchConnector(AzureSearchConnector):
    """Specialized connector for Jira index with custom field handling"""
    
    def search_jira_issues(
        self, 
        query: str, 
        project: Optional[str] = None,
        issue_type: Optional[str] = None,
        status: Optional[str] = None,
        top: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search Jira issues with optional filters
        
        Args:
            query: Search query
            project: Optional project filter
            issue_type: Optional issue type filter
            status: Optional status filter
            top: Number of results
            
        Returns:
            List of Jira issues
        """
        filters = []
        
        if project:
            filters.append(f"project eq '{project}'")
        if issue_type:
            filters.append(f"issueType eq '{issue_type}'")
        if status:
            filters.append(f"status eq '{status}'")
        
        filter_expr = " and ".join(filters) if filters else None
        
        return self.search(query, top, filter_expr)
    
    def get_test_cases_from_jira(self, query: str = "*", top: int = 50) -> List[Dict[str, Any]]:
        """
        Retrieve test case related issues from Jira
        
        Args:
            query: Search query (default: all documents)
            top: Number of results
            
        Returns:
            List of test case issues
        """
        # Search for test-related issues
        test_queries = [
            "test case",
            "test scenario", 
            "validation",
            "QA",
            "testing"
        ]
        
        all_results = []
        for tq in test_queries:
            results = self.search(f"{query} {tq}", top=10)
            all_results.extend(results)
        
        # Deduplicate by ID if available
        seen_ids = set()
        unique_results = []
        for result in all_results:
            doc_id = result.get("@search.score", str(result))
            if doc_id not in seen_ids:
                seen_ids.add(doc_id)
                unique_results.append(result)
        
        return unique_results[:top]
