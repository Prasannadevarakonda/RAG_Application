"""
RAG Test Generator Backend API
Implements RAG architecture with:
1. Chatbot endpoint (user-facing)
2. Data source retrieval endpoint
3. Natural language response generation with source citations
"""

from fastapi import FastAPI, HTTPException, Body, UploadFile, File, Form, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from functools import lru_cache
import json
import os
from datetime import datetime
import uvicorn
import requests

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Import Enhanced Document Analyzer for OpenAI-based document understanding
try:
    from enhanced_document_analyzer import get_document_analyzer
    ENHANCED_ANALYZER_AVAILABLE = True
    print("[STARTUP] ✅ Enhanced Document Analyzer loaded (OpenAI integration)")
except ImportError as e:
    ENHANCED_ANALYZER_AVAILABLE = False
    print(f"[STARTUP] ⚠️  Enhanced Document Analyzer not available: {e}")
    print("[STARTUP]    Using fallback variance generation")

# Initialize FastAPI app
app = FastAPI(
    title="RAG Test Generator API",
    description="AI-powered test case generation with RAG architecture",
    version="1.0.0"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://localhost:3003", "http://localhost:4000", "http://localhost:5173", "http://localhost:5001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add GZip compression for better performance
app.add_middleware(GZipMiddleware, minimum_size=1000)

# ============================================
# DATA MODELS
# ============================================

class ChatRequest(BaseModel):
    """Request model for chatbot endpoint"""
    message: str
    data_sources: List[str]
    test_types: List[str]
    conversation_history: Optional[List[Dict[str, str]]] = []

class ChatResponse(BaseModel):
    """Response model for chatbot endpoint"""
    response: str
    test_cases: List[Dict[str, Any]]
    sources: List[Dict[str, str]]
    metadata: Dict[str, Any]

class DataSourceRequest(BaseModel):
    """Request model for data source retrieval"""
    query: str
    sources: List[str]
    top_k: int = 5

class RetrievedDocument(BaseModel):
    """Retrieved document from data sources"""
    content: str
    source: str
    relevance_score: float
    metadata: Dict[str, Any]

# ============================================
# CACHED DATA LOADERS (Performance Optimization)
# ============================================

@lru_cache(maxsize=1)
def load_test_catalog() -> List[Dict]:
    """Load comprehensive test catalog with caching"""
    try:
        with open('comprehensive_test_catalog.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@lru_cache(maxsize=1)
def load_test_cases() -> List[Dict]:
    """Load basic test cases with caching"""
    try:
        with open('test_cases.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@lru_cache(maxsize=1)
def load_advanced_test_cases() -> List[Dict]:
    """Load advanced test cases with caching"""
    try:
        with open('advanced_test_cases.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

# ============================================
# DATA SOURCE CONNECTORS
# ============================================

class DataSourceManager:
    """Manages connections to various data sources with lazy loading"""
    
    def __init__(self):
        # Use lazy loading - data is loaded only when accessed via cached functions
        pass
        
    @property
    def test_catalog(self) -> List[Dict]:
        return load_test_catalog()
    
    @property
    def test_cases(self) -> List[Dict]:
        return load_test_cases()
    
    @property
    def advanced_test_cases(self) -> List[Dict]:
        return load_advanced_test_cases()
    
    def _load_test_catalog(self) -> List[Dict]:
        """Load comprehensive test catalog"""
        return load_test_catalog()
    
    def _load_test_cases(self) -> List[Dict]:
        """Load basic test cases"""
        return load_test_cases()
    
    def _load_advanced_test_cases(self) -> List[Dict]:
        """Load advanced test cases"""
        return load_advanced_test_cases()
    
    def search_relevant_tests(self, query: str, sources: List[str], top_k: int = 5) -> List[RetrievedDocument]:
        """Search for relevant test cases based on query"""
        all_tests = []
        
        # Combine all test sources
        if 'catalog' in sources or 'all' in sources:
            all_tests.extend(self.test_catalog)
        if 'basic' in sources or 'all' in sources:
            all_tests.extend(self.test_cases)
        if 'advanced' in sources or 'all' in sources:
            all_tests.extend(self.advanced_test_cases)
        
        # Simple keyword-based relevance scoring
        query_lower = query.lower()
        scored_tests = []
        
        for test in all_tests:
            score = self._calculate_relevance(query_lower, test)
            if score > 0:
                scored_tests.append({
                    'test': test,
                    'score': score
                })
        
        # Sort by relevance score
        scored_tests.sort(key=lambda x: x['score'], reverse=True)
        
        # Convert to RetrievedDocument format
        results = []
        for item in scored_tests[:top_k]:
            test = item['test']
            results.append(RetrievedDocument(
                content=self._format_test_content(test),
                source=self._get_source_name(test),
                relevance_score=item['score'],
                metadata={
                    'test_id': test.get('test_id', 'N/A'),
                    'category': test.get('category', 'N/A'),
                    'priority': test.get('priority', 'N/A')
                }
            ))
        
        return results
    
    def _calculate_relevance(self, query: str, test: Dict) -> float:
        """Calculate relevance score between query and test case"""
        score = 0.0
        
        # Check various fields for query terms
        searchable_fields = [
            ('category', 3.0),
            ('scenario', 2.0),
            ('description', 2.0),
            ('test_name', 2.0),
            ('sub_category', 1.5),
            ('query', 1.5),
            ('expected_result', 1.0),
            ('tags', 1.0)
        ]
        
        for field, weight in searchable_fields:
            if field in test:
                field_value = str(test[field]).lower()
                # Count matching words
                query_words = query.split()
                matches = sum(1 for word in query_words if len(word) > 2 and word in field_value)
                score += matches * weight
        
        return score
    
    def _format_test_content(self, test: Dict) -> str:
        """Format test case as readable text"""
        lines = []
        
        if 'test_name' in test:
            lines.append(f"Test: {test['test_name']}")
        elif 'scenario' in test:
            lines.append(f"Scenario: {test['scenario']}")
        
        if 'category' in test:
            lines.append(f"Category: {test['category']}")
        
        if 'description' in test:
            lines.append(f"Description: {test['description']}")
        
        if 'expected_result' in test or 'expected_behavior' in test:
            expected = test.get('expected_result') or test.get('expected_behavior')
            lines.append(f"Expected: {expected}")
        
        if 'priority' in test:
            lines.append(f"Priority: {test['priority']}")
        
        return '\n'.join(lines)
    
    def _get_source_name(self, test: Dict) -> str:
        """Determine source file of test case"""
        if 'test_id' in test:
            test_id = test['test_id']
            if test_id.startswith('RAG-'):
                return 'advanced_test_cases.json'
            elif test_id.startswith('TC-'):
                return 'comprehensive_test_catalog.json'
        return 'test_cases.json'

# Initialize data source manager
data_manager = DataSourceManager()

# ============================================
# RAG PIPELINE
# ============================================

class RAGPipeline:
    """Implements RAG workflow: Retrieve → Process → Generate"""
    
    def __init__(self, data_manager: DataSourceManager):
        self.data_manager = data_manager
    
    def process_query(self, query: str, data_sources: List[str], test_types: List[str]) -> Dict[str, Any]:
        """
        Main RAG pipeline:
        1. Retrieve relevant test cases from data sources
        2. Process and filter based on test types
        3. Generate natural language response with citations
        """
        
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.data_manager.search_relevant_tests(
            query=query,
            sources=data_sources,
            top_k=10
        )
        
        # Step 2: Filter by test types if specified
        if test_types and test_types != ['all']:
            retrieved_docs = [
                doc for doc in retrieved_docs
                if any(test_type.lower() in doc.metadata['category'].lower() 
                      for test_type in test_types)
            ]
        
        # Step 3: Generate response
        response_text = self._generate_natural_language_response(query, retrieved_docs)
        
        # Step 4: Extract structured test cases
        test_cases = self._extract_test_cases(retrieved_docs)
        
        # Step 5: Prepare source references
        sources = self._prepare_sources(retrieved_docs)
        
        return {
            'response': response_text,
            'test_cases': test_cases,
            'sources': sources,
            'metadata': {
                'retrieved_count': len(retrieved_docs),
                'query': query,
                'timestamp': datetime.now().isoformat()
            }
        }
    
    def _generate_natural_language_response(self, query: str, docs: List[RetrievedDocument]) -> str:
        """Generate natural language response with source citations"""
        
        if not docs:
            return (
                f"I couldn't find any test cases matching '{query}'. "
                f"Try rephrasing your question or selecting different data sources."
            )
        
        # Build response with citations
        response_parts = [
            f"Based on your query '{query}', I found {len(docs)} relevant test cases:\n"
        ]
        
        # Summarize top findings
        for i, doc in enumerate(docs[:5], 1):
            category = doc.metadata.get('category', 'Unknown')
            test_id = doc.metadata.get('test_id', 'N/A')
            
            # Extract key info from content
            lines = doc.content.split('\n')
            test_name = lines[0] if lines else "Test case"
            
            response_parts.append(
                f"\n{i}. **{test_name}** (Category: {category})\n"
                f"   - Source: {doc.source}\n"
                f"   - Test ID: {test_id}\n"
                f"   - Relevance: {doc.relevance_score:.2f}\n"
            )
        
        if len(docs) > 5:
            response_parts.append(f"\n...and {len(docs) - 5} more test cases below.")
        
        response_parts.append(
            "\n\n💡 You can view detailed test steps, expected results, and export options in the test cases panel below."
        )
        
        return ''.join(response_parts)
    
    def _extract_test_cases(self, docs: List[RetrievedDocument]) -> List[Dict[str, Any]]:
        """Extract structured test cases from retrieved documents"""
        test_cases = []
        
        for doc in docs:
            # Parse content back to structured format
            lines = doc.content.split('\n')
            test_case = {
                'id': doc.metadata.get('test_id', f'TC-{len(test_cases)+1:03d}'),
                'category': doc.metadata.get('category', 'Unknown'),
                'priority': doc.metadata.get('priority', 'Medium'),
                'source': doc.source,
                'relevance_score': doc.relevance_score,
                'content': doc.content
            }
            
            # Extract specific fields
            for line in lines:
                if line.startswith('Test:') or line.startswith('Scenario:'):
                    test_case['title'] = line.split(':', 1)[1].strip()
                elif line.startswith('Description:'):
                    test_case['description'] = line.split(':', 1)[1].strip()
                elif line.startswith('Expected:'):
                    test_case['expected_result'] = line.split(':', 1)[1].strip()
            
            test_cases.append(test_case)
        
        return test_cases
    
    def _prepare_sources(self, docs: List[RetrievedDocument]) -> List[Dict[str, str]]:
        """Prepare source references for citations"""
        sources = []
        seen_sources = set()
        
        for doc in docs:
            if doc.source not in seen_sources:
                sources.append({
                    'name': doc.source,
                    'type': 'JSON Test Catalog',
                    'test_count': sum(1 for d in docs if d.source == doc.source)
                })
                seen_sources.add(doc.source)
        
        return sources

# Initialize RAG pipeline
rag_pipeline = RAGPipeline(data_manager)

# ============================================
# API ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "RAG Test Generator API",
        "version": "1.0.0",
        "endpoints": {
            "chatbot": "/api/chat",
            "data_sources": "/api/retrieve",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_sources": {
            "test_catalog": len(data_manager.test_catalog),
            "basic_tests": len(data_manager.test_cases),
            "advanced_tests": len(data_manager.advanced_test_cases)
        }
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main chatbot endpoint - User-facing interface
    
    This endpoint:
    1. Receives user query and preferences
    2. Triggers RAG pipeline
    3. Returns natural language response with test cases and citations
    """
    try:
        # Process query through RAG pipeline
        result = rag_pipeline.process_query(
            query=request.message,
            data_sources=request.data_sources,
            test_types=request.test_types
        )
        
        return ChatResponse(
            response=result['response'],
            test_cases=result['test_cases'],
            sources=result['sources'],
            metadata=result['metadata']
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.post("/api/retrieve")
async def retrieve_endpoint(request: DataSourceRequest):
    """
    Data source retrieval endpoint
    
    This endpoint:
    1. Connects to underlying data sources
    2. Retrieves relevant test cases
    3. Returns raw retrieved documents with metadata
    """
    try:
        # Retrieve documents from data sources
        documents = data_manager.search_relevant_tests(
            query=request.query,
            sources=request.sources,
            top_k=request.top_k
        )
        
        return {
            "query": request.query,
            "retrieved_count": len(documents),
            "documents": [doc.dict() for doc in documents],
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving data: {str(e)}")

@app.get("/api/sources")
async def list_sources():
    """List available data sources"""
    return {
        "sources": [
            {
                "id": "catalog",
                "name": "Comprehensive Test Catalog",
                "test_count": len(data_manager.test_catalog),
                "file": "comprehensive_test_catalog.json"
            },
            {
                "id": "basic",
                "name": "Basic Test Cases",
                "test_count": len(data_manager.test_cases),
                "file": "test_cases.json"
            },
            {
                "id": "advanced",
                "name": "Advanced Test Cases",
                "test_count": len(data_manager.advanced_test_cases),
                "file": "advanced_test_cases.json"
            }
        ],
        "total_tests": len(data_manager.test_catalog) + len(data_manager.test_cases) + len(data_manager.advanced_test_cases)
    }

@app.get("/api/categories")
async def list_categories():
    """List all available test categories"""
    categories = set()
    
    for test in data_manager.test_catalog + data_manager.test_cases + data_manager.advanced_test_cases:
        if 'category' in test:
            categories.add(test['category'])
    
    return {
        "categories": sorted(list(categories)),
        "count": len(categories)
    }

# ============================================
# CONFIGURATION PERSISTENCE
# ============================================

import json
from pathlib import Path

# Configuration file path
CONFIG_FILE = Path("connector_configurations.json")

def save_configurations():
    """Save all configurations to file"""
    try:
        configs = {
            "source_configurations": source_configurations,
            "active_connections_metadata": {
                name: {
                    "search_url": conn.search_url if hasattr(conn, 'search_url') else None,
                    "index_name": conn.index_name if hasattr(conn, 'index_name') else None,
                    "api_key": conn.api_key[:10] + "..." if hasattr(conn, 'api_key') and conn.api_key else None  # Store partial key for ref
                }
                for name, conn in active_connections.items()
            },
            "sharepoint_configs": {
                name: {
                    "site_url": conn.site_url if hasattr(conn, 'site_url') else None,
                    "tenant_id": conn.tenant_id if hasattr(conn, 'tenant_id') else None,
                    "client_id": conn.client_id if hasattr(conn, 'client_id') else None
                }
                for name, conn in sharepoint_connections.items()
            },
            "jira_configs": {
                name: {
                    "jira_url": conn.jira_url if hasattr(conn, 'jira_url') else None,
                    "email": conn.email if hasattr(conn, 'email') else None
                }
                for name, conn in jira_direct_connections.items()
            }
        }
        
        with open(CONFIG_FILE, 'w') as f:
            json.dump(configs, f, indent=2)
        
        print(f"[OK] Configurations saved to {CONFIG_FILE}")
    except Exception as e:
        print(f"[ERROR] Error saving configurations: {e}")

def load_configurations():
    """Load configurations from file on startup"""
    try:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r') as f:
                configs = json.load(f)
            
            # Restore source configurations
            source_configurations.update(configs.get("source_configurations", {}))
            
            # Recreate connectors from saved config
            for source_id, config in source_configurations.items():
                conn_type = config.get('config', {}).get('connection_type')
                
                # Recreate Azure Search connectors
                if conn_type == 'azure_search':
                    try:
                        cfg = config['config']
                        if cfg.get('api_key') and AZURE_SEARCH_AVAILABLE:
                            if source_id == 'jira':
                                connector = JiraSearchConnector(
                                    search_url=cfg['search_url'],
                                    api_key=cfg['api_key'],
                                    index_name=cfg['index_name']
                                )
                            else:
                                connector = AzureSearchConnector(
                                    search_url=cfg['search_url'],
                                    api_key=cfg['api_key'],
                                    index_name=cfg['index_name']
                                )
                            active_connections[source_id] = connector
                            print(f"   [OK] Recreated {source_id} Azure Search connector")
                    except Exception as e:
                        print(f"   [WARNING] Could not recreate {source_id} Azure Search connector: {e}")
                
                # Recreate Direct Jira API connectors
                elif conn_type == 'direct_api' and source_id == 'jira':
                    try:
                        cfg = config['config']
                        if cfg.get('api_token'):
                            from jira_direct_connector import JiraConnector
                            connector = JiraConnector(
                                jira_url=cfg['jira_url'],
                                email=cfg['email'],
                                api_token=cfg['api_token']
                            )
                            jira_direct_connections[source_id] = connector
                            print(f"   [OK] Recreated {source_id} Direct API connector")
                    except Exception as e:
                        print(f"   [WARNING] Could not recreate {source_id} Direct API connector: {e}")
            
            print(f"[OK] Loaded {len(source_configurations)} source configurations")
            return configs
        else:
            print("[INFO] No saved configurations found")
            return {}
    except Exception as e:
        print(f"[ERROR] Error loading configurations: {e}")
        return {}

# ============================================
# DATA SOURCE CONFIGURATION ENDPOINTS
# ============================================

# Store source configurations in memory (synced to file)
source_configurations = {}

# Store SharePoint and Jira connections (initialize before load_configurations)
sharepoint_connections = {}
jira_direct_connections = {}
github_connections = {}

# Load configurations on startup
print("[STARTUP] Loading saved configurations...")
saved_config_data = load_configurations()

@app.post("/api/sources/{source_id}/configure")
async def configure_source(source_id: str, config: Dict[str, Any] = Body(...)):
    """
    Configure a data source connection
    
    Saves the configuration for the specified source (GitHub, Jira, SharePoint, etc.)
    """
    try:
        # Validate source_id
        valid_sources = ['github', 'jira', 'sharepoint', 'azure_devops', 'confluence', 'servicenow']
        if source_id not in valid_sources:
            raise HTTPException(status_code=400, detail=f"Invalid source_id. Must be one of: {valid_sources}")
        
        # Store configuration
        source_configurations[source_id] = {
            'config': config,
            'configured_at': datetime.now().isoformat(),
            'status': 'connected'
        }
        
        # Save to file
        save_configurations()
        
        print(f"[OK] Configured {source_id}: {list(config.keys())}")
        
        return {
            "source_id": source_id,
            "status": "success",
            "message": f"{source_id.title()} configured successfully",
            "configured_at": source_configurations[source_id]['configured_at']
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Configuration failed: {str(e)}")

@app.get("/api/sources/{source_id}/files")
async def get_source_files(source_id: str):
    """
    Retrieve files/documents from a configured data source
    
    Returns a list of available files from the specified source
    """
    try:
        # Check if source is configured
        if source_id not in source_configurations:
            # Return sample data for demo purposes
            sample_files = _get_sample_files(source_id)
            return {
                "source_id": source_id,
                "data_source": "Sample Data (Not Configured)",
                "total": len(sample_files),
                "data": sample_files
            }
        
        # JIRA: Fetch from Azure Search if configured
        if source_id == "jira" and "jira" in active_connections:
            try:
                connector = active_connections["jira"]
                
                # Search for all issues (no filter)
                result = connector.search_jira_issues(
                    search_text="*",  # Get all
                    max_results=10  # Reduced for faster initial load
                )
                
                if result.get("status") == "success" and result.get("results"):
                    issues = result["results"]
                    
                    # Transform to file format for UI
                    files = []
                    for issue in issues:
                        files.append({
                            "id": issue.get("issue_key", f"jira-{len(files)}"),
                            "name": f"{issue.get('issue_key', 'N/A')}: {issue.get('summary', 'No summary')}",
                            "type": issue.get("issue_type", "task").lower(),
                            "path": issue.get("issue_key", ""),
                            "size": "N/A",
                            "last_modified": issue.get("updated", "N/A"),
                            "status": issue.get("status", "N/A"),
                            "priority": issue.get("priority", "N/A"),
                            "project": issue.get("project", "N/A")
                        })
                    
                    return {
                        "source_id": source_id,
                        "data_source": f"Azure Search - {connector.index_name}",
                        "total": len(files),
                        "data": files,
                        "configured_at": source_configurations[source_id].get('configured_at'),
                        "connection_type": "azure_search"
                    }
                else:
                    # No results from Azure Search
                    return {
                        "source_id": source_id,
                        "data_source": f"Azure Search - {connector.index_name}",
                        "total": 0,
                        "data": [],
                        "message": "No issues found in Azure Search index. Index may be empty or need reindexing.",
                        "configured_at": source_configurations[source_id].get('configured_at'),
                        "connection_type": "azure_search"
                    }
            except Exception as e:
                print(f"Error fetching from Azure Search: {e}")
                # Fall through to sample data
        
        # JIRA: Try Direct API if configured
        print(f"[DEBUG] Checking Jira Direct API - source_id: {source_id}, jira_direct_connections keys: {list(jira_direct_connections.keys())}")
        if source_id == "jira" and "jira" in jira_direct_connections:
            try:
                connector = jira_direct_connections["jira"]
                print(f"[DEBUG] Found Jira connector, fetching issues...")
                
                # Get issues from Direct API (reduced for faster initial load)
                issues_result = connector.get_issues(max_results=10)
                print(f"[DEBUG] Issues result status: {issues_result.get('status')}, count: {len(issues_result.get('issues', []))}")
                
                # Log error details if failed
                if issues_result.get("status") == "error":
                    print(f"[ERROR] Jira API error: {issues_result.get('message')}")
                    print(f"[ERROR] Details: {issues_result.get('details')}")
                
                if issues_result.get("status") == "success" and issues_result.get("issues"):
                    issues = issues_result["issues"]
                    
                    # Transform to file format for UI
                    files = []
                    for issue in issues:
                        files.append({
                            "id": issue.get("key", f"jira-{len(files)}"),
                            "name": f"{issue.get('key', 'N/A')}: {issue.get('summary', 'No summary')}",
                            "type": issue.get("issue_type", "task").lower(),
                            "path": issue.get("key", ""),
                            "size": "N/A",
                            "last_modified": issue.get("updated", "N/A"),
                            "status": issue.get("status", "N/A"),
                            "priority": issue.get("priority", "N/A"),
                            "project": issue.get("project", "N/A")
                        })
                    
                    return {
                        "source_id": source_id,
                        "data_source": f"Jira Direct API - {connector.jira_url}",
                        "total": len(files),
                        "data": files,
                        "configured_at": source_configurations[source_id].get('configured_at'),
                        "connection_type": "direct_api"
                    }
            except Exception as e:
                print(f"Error fetching from Jira Direct API: {e}")
                # Fall through to sample data
        
        # GITHUB: Fetch from GitHub if configured
        if source_id == "github" and "github" in github_connections:
            try:
                gh_config = github_connections["github"]
                print(f"[DEBUG] Fetching from GitHub: {gh_config.get('repo')}")
                
                import requests
                
                # Prepare headers with authentication
                headers = {
                    "Accept": "application/vnd.github+json",
                    "X-GitHub-Api-Version": "2022-11-28"
                }
                
                # Add authentication
                if gh_config.get('token'):
                    headers["Authorization"] = f"Bearer {gh_config['token']}"
                elif gh_config.get('username') and gh_config.get('password'):
                    # GitHub deprecated basic auth, but if token is in password field...
                    headers["Authorization"] = f"Bearer {gh_config['password']}"
                
                # Get repository contents
                repo = gh_config.get('repo', '')
                branch = gh_config.get('branch', 'main')
                path = gh_config.get('path', '')
                
                # API URL for repository contents
                api_url = f"https://api.github.com/repos/{repo}/contents/{path}"
                if branch:
                    api_url += f"?ref={branch}"
                
                response = requests.get(api_url, headers=headers, timeout=5)  # ⚡ Faster timeout
                
                if response.status_code == 200:
                    contents = response.json()
                    
                    # Transform to file format for UI
                    files = []
                    for item in contents if isinstance(contents, list) else [contents]:
                        files.append({
                            "id": f"gh-{len(files)}",
                            "name": item.get('name', 'Unknown'),
                            "type": item.get('type', 'file'),  # file, dir, etc.
                            "path": item.get('path', ''),
                            "size": f"{item.get('size', 0) / 1024:.1f} KB" if item.get('size') else 'N/A',
                            "last_modified": "N/A",  # GitHub API doesn't provide this in contents endpoint
                            "sha": item.get('sha', '')
                        })
                    
                    return {
                        "source_id": source_id,
                        "data_source": f"GitHub - {repo}",
                        "total": len(files),
                        "data": files,
                        "configured_at": gh_config.get('configured_at'),
                        "connection_type": "github_api"
                    }
                else:
                    print(f"[ERROR] GitHub API error: {response.status_code} - {response.text}")
            
            except Exception as e:
                print(f"Error fetching from GitHub: {e}")
                # Fall through to sample data
        
        # SHAREPOINT: Fetch from SharePoint if configured
        if source_id == "sharepoint" and "sharepoint" in sharepoint_connections:
            try:
                sp_config = sharepoint_connections["sharepoint"]
                print(f"[SharePoint] Attempting to fetch files via Graph API from: {sp_config.get('site_url')}")
                
                # Use Microsoft Graph API
                token = get_sharepoint_graph_token(
                    sp_config["tenant_id"],
                    sp_config["client_id"],
                    sp_config["client_secret"]
                )
                
                site_data = resolve_sharepoint_site(token, sp_config["site_url"])
                site_id = site_data.get('id')
                
                drives = list_sharepoint_drives(token, site_id)
                
                # 🔥 FIX: Extract ONLY the library name (before any "/")
                # Handle empty strings and None values
                library_path_raw = sp_config.get("library_path", "Documents") or "Documents"
                library_name = library_path_raw.split('/')[0].strip() if library_path_raw.strip() else "Documents"
                
                # 🔥 FIX: Smart drive matching with common variations
                target_drive = None
                
                # Try exact match first
                for drive in drives:
                    drive_name = drive.get('name', '')
                    if drive_name.lower() == library_name.lower():
                        target_drive = drive
                        break
                
                # Try common variations
                if not target_drive:
                    common_mappings = {
                        'shared documents': ['Documents', 'Shared Documents'],
                        'documents': ['Documents', 'Shared Documents'],
                        'document library': ['Documents'],
                    }
                    
                    library_lower = library_name.lower()
                    if library_lower in common_mappings:
                        for variant in common_mappings[library_lower]:
                            for drive in drives:
                                if drive.get('name', '').lower() == variant.lower():
                                    target_drive = drive
                                    break
                            if target_drive:
                                break
                
                # Fallback to first drive
                if not target_drive and drives:
                    target_drive = drives[0]
                
                if target_drive:
                    drive_id = target_drive.get('id')
                    drive_name = target_drive.get('name')
                    
                    print(f"[SharePoint] ✅ Fetching from '{drive_name}' (max_depth=1, max_files=30)")
                    
                    try:
                        # Fetch files recursively (OPTIMIZED: reduced depth and file count for speed)
                        # max_depth=1 means only root level + 1 subfolder level (faster)
                        items = list_sharepoint_files_recursive(token, drive_id, max_files=30, max_depth=1)
                        
                        if not items:
                            print(f"[SharePoint] ⚠️ No items in '{drive_name}' (check permissions or library is empty)")
                            
                        files = []
                        for item in items:
                            item_name = item.get('name', 'Unknown')
                            is_folder = item.get('_is_folder', False)
                            
                            file_size = item.get("size", 0)
                            size_kb = file_size / 1024 if file_size else 0
                            size_str = f"{size_kb:.1f} KB" if size_kb < 1024 else f"{size_kb/1024:.1f} MB"
                            
                            # Get folder path if available
                            folder_path = item.get('_folder_path', '')
                            full_path = f"/{drive_name}/{folder_path}/{item_name}" if folder_path else f"/{drive_name}/{item_name}"
                            
                            files.append({
                                "id": item.get("id", f"sp-{len(files)}"),
                                "name": item_name,
                                "type": "folder" if is_folder else "document",
                                "path": full_path.replace('//', '/'),  # Clean up double slashes
                                "size": "Folder" if is_folder else (size_str if file_size else "N/A"),
                                "last_modified": (item.get("lastModifiedDateTime", ""))[:10],
                                "is_folder": is_folder,
                                "drive_name": drive_name
                            })
                        
                        print(f"[SharePoint] ✅ Loaded {len(files)} items from '{drive_name}'")
                        
                        return {
                            "source_id": source_id,
                            "data_source": f"SharePoint - {sp_config['site_url']}",
                            "library": drive_name,
                            "total": len(files),
                            "data": files,
                            "configured_at": source_configurations[source_id].get('configured_at'),
                            "connection_type": "sharepoint_graph_api",
                            "drive_id": drive_id,
                            "drive_name": drive_name
                        }
                        
                    except Exception as fetch_error:
                        error_detail = str(fetch_error)
                        print(f"[SharePoint] ❌ Error fetching files from drive '{drive_name}': {error_detail}")
                        
                        return {
                            "source_id": source_id,
                            "data_source": f"SharePoint - {sp_config['site_url']} (Fetch Error)",
                            "total": 0,
                            "data": [],
                            "error": error_detail,
                            "error_type": "file_fetch_error",
                            "message": f"⚠️ Could not fetch files from drive '{drive_name}'. Check permissions: Sites.Read.All, Files.Read.All",
                            "connection_type": "sharepoint_graph_api",
                            "drive_id": drive_id,
                            "drive_name": drive_name
                        }
                else:
                    print(f"[SharePoint] ❌ No drives found or could not match library")
                    return {
                        "source_id": source_id,
                        "data_source": f"SharePoint - {sp_config['site_url']} (No Drives)",
                        "total": 0,
                        "data": [],
                        "error": "No document libraries found",
                        "error_type": "no_drives",
                        "message": "⚠️ No document libraries found in this SharePoint site",
                        "connection_type": "sharepoint_graph_api"
                    }
                
            except Exception as e:
                error_msg = str(e)
                print(f"[SharePoint] Error fetching files: {error_msg}")
                
                # Return error instead of falling through to sample data
                return {
                    "source_id": source_id,
                    "data_source": "SharePoint (Error)",
                    "total": 0,
                    "data": [],
                    "error": error_msg,
                    "error_type": "fetch_error",
                    "message": "[WARNING] Could not fetch SharePoint files. Check authentication or permissions.",
                    "connection_type": "sharepoint_graph_api"
                }
        
        # Default: return sample data for sources not yet implemented
        sample_files = _get_sample_files(source_id)
        
        return {
            "source_id": source_id,
            "data_source": source_configurations[source_id].get('config', {}).get('repo') or 
                          source_configurations[source_id].get('config', {}).get('organization') or
                          source_configurations[source_id].get('config', {}).get('instanceUrl') or
                          "Configured Source (Using Sample Data)",
            "total": len(sample_files),
            "data": sample_files,
            "configured_at": source_configurations[source_id].get('configured_at'),
            "note": "Real data fetching not yet implemented for this source type"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving files: {str(e)}")

def _get_sample_files(source_id: str) -> List[Dict[str, Any]]:
    """Generate sample files for each data source"""
    
    sample_files_map = {
        'github': [
            {"id": "gh-1", "name": "README.md", "type": "markdown", "path": "/README.md", "size": "4.2 KB", "last_modified": "2024-03-20"},
            {"id": "gh-2", "name": "src/main.py", "type": "python", "path": "/src/main.py", "size": "8.5 KB", "last_modified": "2024-03-19"},
            {"id": "gh-3", "name": "tests/test_unit.py", "type": "python", "path": "/tests/test_unit.py", "size": "12.1 KB", "last_modified": "2024-03-18"},
            {"id": "gh-4", "name": "docs/API.md", "type": "markdown", "path": "/docs/API.md", "size": "6.7 KB", "last_modified": "2024-03-17"},
            {"id": "gh-5", "name": "CONTRIBUTING.md", "type": "markdown", "path": "/CONTRIBUTING.md", "size": "3.1 KB", "last_modified": "2024-03-16"},
        ],
        'jira': [
            {"id": "jira-1", "name": "PROJ-123: User Authentication", "type": "story", "path": "PROJ-123", "size": "N/A", "last_modified": "2024-03-20"},
            {"id": "jira-2", "name": "PROJ-124: API Integration", "type": "task", "path": "PROJ-124", "size": "N/A", "last_modified": "2024-03-19"},
            {"id": "jira-3", "name": "PROJ-125: Bug Fix - Login", "type": "bug", "path": "PROJ-125", "size": "N/A", "last_modified": "2024-03-18"},
            {"id": "jira-4", "name": "PROJ-126: Performance Optimization", "type": "task", "path": "PROJ-126", "size": "N/A", "last_modified": "2024-03-17"},
        ],
        'sharepoint': [
            {"id": "sp-1", "name": "Policy Document.docx", "type": "document", "path": "/Documents/Policy Document.docx", "size": "156 KB", "last_modified": "2024-03-20"},
            {"id": "sp-2", "name": "Team Guidelines.pdf", "type": "pdf", "path": "/Documents/Team Guidelines.pdf", "size": "892 KB", "last_modified": "2024-03-19"},
            {"id": "sp-3", "name": "Meeting Notes.docx", "type": "document", "path": "/Documents/Meeting Notes.docx", "size": "45 KB", "last_modified": "2024-03-18"},
            {"id": "sp-4", "name": "Project Plan.xlsx", "type": "spreadsheet", "path": "/Documents/Project Plan.xlsx", "size": "234 KB", "last_modified": "2024-03-17"},
        ],
        'azure_devops': [
            {"id": "az-1", "name": "Sprint 23 Work Items", "type": "work_items", "path": "Sprint-23", "size": "N/A", "last_modified": "2024-03-20"},
            {"id": "az-2", "name": "Pipeline: Build & Deploy", "type": "pipeline", "path": "main-pipeline", "size": "N/A", "last_modified": "2024-03-19"},
            {"id": "az-3", "name": "Repository: Main", "type": "repo", "path": "main", "size": "N/A", "last_modified": "2024-03-18"},
        ],
        'confluence': [
            {"id": "cf-1", "name": "API Documentation", "type": "page", "path": "/spaces/TECH/pages/API", "size": "N/A", "last_modified": "2024-03-20"},
            {"id": "cf-2", "name": "Architecture Overview", "type": "page", "path": "/spaces/TECH/pages/Architecture", "size": "N/A", "last_modified": "2024-03-19"},
            {"id": "cf-3", "name": "Deployment Guide", "type": "page", "path": "/spaces/TECH/pages/Deployment", "size": "N/A", "last_modified": "2024-03-18"},
        ],
        'servicenow': [
            {"id": "sn-1", "name": "INC0012345 - Server Down", "type": "incident", "path": "INC0012345", "size": "N/A", "last_modified": "2024-03-20"},
            {"id": "sn-2", "name": "RITM0067890 - Access Request", "type": "request", "path": "RITM0067890", "size": "N/A", "last_modified": "2024-03-19"},
            {"id": "sn-3", "name": "CHG0045678 - System Update", "type": "change", "path": "CHG0045678", "size": "N/A", "last_modified": "2024-03-18"},
        ]
    }
    
    return sample_files_map.get(source_id, [])

@app.get("/api/sources/{source_id}/status")
async def get_source_status(source_id: str):
    """Check connection status of a data source"""
    if source_id in source_configurations:
        return {
            "source_id": source_id,
            "status": "connected",
            "configured": True,
            "configured_at": source_configurations[source_id].get('configured_at'),
            "last_checked": datetime.now().isoformat()
        }
    else:
        return {
            "source_id": source_id,
            "status": "not_connected",
            "configured": False,
            "last_checked": datetime.now().isoformat()
        }

# ============================================
# TEST GENERATION ENDPOINTS
# ============================================

@app.post("/api/tests/generate")
async def generate_tests(request: Dict[str, Any] = Body(...)):
    """
    Generate SOURCE-SPECIFIC test cases based on actual data from selected sources
    
    Request body:
    - description: User's test description
    - source_ids: List of source IDs (e.g., ['github', 'jira', 'sharepoint'])
    - test_type_ids: List of test type IDs
    - selected_file_ids: List of selected file IDs
    
    Returns source-specific, context-aware test cases based on real data
    """
    try:
        from source_specific_test_generator import TestGeneratorFactory
        
        description = request.get('description', '')
        source_ids = request.get('source_ids', [])
        test_type_ids = request.get('test_type_ids', [])
        selected_file_ids = request.get('selected_file_ids', [])
        selected_file_details = request.get('selected_file_details', [])  # NEW: Get file details with names
        test_type_details = request.get('test_type_details', [])
        generation_mode = request.get('generation_mode', 'basic')
        strict_selection_mode = request.get('strict_selection_mode', False)
        
        # Extract file names from file details for fallback matching
        selected_file_names = [f.get('name') for f in selected_file_details if f.get('name')] if selected_file_details else []
        
        print(f"\n{'='*80}")
        print(f"🔬 TEST GENERATION - {'STRICT SELECTION' if strict_selection_mode else 'STANDARD'} MODE")
        print(f"{'='*80}")
        print(f"[TEST GENERATION] Mode: {'AI-ENHANCED EXHAUSTIVE' if generation_mode == 'ai' else 'BASIC'}")
        print(f"[TEST GENERATION] Sources: {source_ids}")
        print(f"[TEST GENERATION] Test Types: {test_type_ids}")
        print(f"[TEST GENERATION] Selected Files: {len(selected_file_ids) if selected_file_ids else 'None (all files)'}")
        print(f"[TEST GENERATION] Selected File Names: {selected_file_names[:5]}")  # NEW: Show file names
        print(f"[TEST GENERATION] Strict Selection: {strict_selection_mode}")
        print(f"[TEST GENERATION] Checklist Items: {len([c for t in test_type_details for c in t.get('checklist', [])])} total")
        print(f"{'='*80}")
        
        # STRICT ENFORCEMENT: If strict mode and no files selected, reject
        if strict_selection_mode and (not selected_file_ids or len(selected_file_ids) == 0):
            print(f"[TEST GENERATION] [ERROR] STRICT MODE VIOLATION: No files selected")
            return {
                "success": False,
                "message": "[WARNING] STRICT SELECTION MODE: No files selected. Please select specific files to generate tests.",
                "test_cases": [],
                "summary": {
                    "total_tests": 0,
                    "by_source": {},
                    "errors": ["No files selected in strict selection mode"]
                }
            }
        
        all_generated_tests = []
        generation_errors = []
        
        # Generate tests for EACH source separately to avoid cross-source leakage
        for source_id in source_ids:
            try:
                print(f"\n[TEST GENERATION] Processing source: {source_id}")
                
                # Step 1: Fetch ACTUAL data from the source API
                source_data_response = await get_source_files(source_id)
                
                if not source_data_response or 'data' not in source_data_response:
                    print(f"[TEST GENERATION] [WARNING]  No data available for source: {source_id}")
                    generation_errors.append({
                        'source': source_id,
                        'error': 'No data available from source'
                    })
                    continue
                
                print(f"[TEST GENERATION] Retrieved {len(source_data_response.get('data', []))} items from {source_id}")
                
                # Step 1.5: STRICT FILTER - Process ONLY selected files
                if selected_file_ids and len(selected_file_ids) > 0:
                    original_count = len(source_data_response.get('data', []))
                    print(f"[STRICT FILTER] Filtering {original_count} items to {len(selected_file_ids)} selected IDs...")
                    print(f"[STRICT FILTER] DEBUG - Frontend sent these IDs: {selected_file_ids}")
                    print(f"[STRICT FILTER] DEBUG - Frontend sent these names: {selected_file_names}")
                    print(f"[STRICT FILTER] DEBUG - Backend has these IDs: {[item.get('id') for item in source_data_response.get('data', [])][:10]}")
                    
                    # First try exact ID match
                    filtered_data = [item for item in source_data_response.get('data', []) 
                                   if item.get('id') in selected_file_ids]
                    
                    if filtered_data:
                        source_data_response['data'] = filtered_data
                        print(f"[STRICT FILTER] [OK] Filtered to {len(filtered_data)} items by ID match")
                        print(f"[STRICT FILTER] Matched IDs: {[item.get('id') for item in filtered_data]}")
                        print(f"[STRICT FILTER] Matched names: {[item.get('name') for item in filtered_data]}")
                    else:
                        # Fallback 1: Try matching by file name (MOST RELIABLE)
                        if selected_file_names:
                            print(f"[STRICT FILTER] DEBUG - No ID match, trying name matching with: {selected_file_names}")
                            filtered_data = [item for item in source_data_response.get('data', []) 
                                           if item.get('name') in selected_file_names]
                            if filtered_data:
                                source_data_response['data'] = filtered_data
                                print(f"[STRICT FILTER] [OK] Filtered to {len(filtered_data)} items by NAME match")
                                print(f"[STRICT FILTER] Matched names: {[item.get('name') for item in filtered_data]}")
                            else:
                                print(f"[STRICT FILTER] DEBUG - No name match either, trying path/ID-as-name matching...")
                                # Fallback 2: Try matching by path or ID-as-name (for legacy)
                                filtered_data = [item for item in source_data_response.get('data', []) 
                                               if item.get('name') in selected_file_ids or 
                                                  any(sel_id in str(item.get('path', '')) for sel_id in selected_file_ids)]
                                if filtered_data:
                                    source_data_response['data'] = filtered_data
                                    print(f"[STRICT FILTER] [OK] Filtered to {len(filtered_data)} items by path match")
                                    print(f"[STRICT FILTER] Matched names: {[item.get('name') for item in filtered_data]}")
                        else:
                            print(f"[STRICT FILTER] DEBUG - No file names provided, trying path matching...")
                            filtered_data = [item for item in source_data_response.get('data', []) 
                                           if item.get('name') in selected_file_ids or 
                                              any(sel_id in str(item.get('path', '')) for sel_id in selected_file_ids)]
                            if filtered_data:
                                source_data_response['data'] = filtered_data
                                print(f"[STRICT FILTER] [OK] Filtered to {len(filtered_data)} items by name/path match")
                                print(f"[STRICT FILTER] Matched names: {[item.get('name') for item in filtered_data]}")
                        
                        # Final check: did we find any matches?
                        if not filtered_data:
                            if strict_selection_mode:
                                print(f"[STRICT FILTER] [ERROR] No matching items found for selected IDs/names")
                                print(f"[STRICT FILTER] Selected IDs: {selected_file_ids[:5]}...")
                                print(f"[STRICT FILTER] Selected Names: {selected_file_names[:5]}...")
                                print(f"[STRICT FILTER] Available IDs: {[item.get('id') for item in source_data_response.get('data', [])][:5]}...")
                                print(f"[STRICT FILTER] Available names: {[item.get('name') for item in source_data_response.get('data', [])][:5]}...")
                                generation_errors.append({
                                    'source': source_id,
                                    'error': f'No files matched the {len(selected_file_ids)} selected IDs/names in strict mode'
                                })
                                continue  # Skip this source in strict mode
                            else:
                                print(f"[STRICT FILTER] [WARNING] No matching items found, using all {original_count} items (non-strict mode)")
                                print(f"[STRICT FILTER] [INFO] This usually means file IDs/names changed - will generate for all files")
                else:
                    if strict_selection_mode:
                        print(f"[STRICT FILTER] [ERROR] Strict mode enabled but no file selection provided")
                        generation_errors.append({
                            'source': source_id,
                            'error': 'Strict selection mode requires file selection'
                        })
                        continue
                    else:
                        print(f"[TEST GENERATION] No file selection - using all {len(source_data_response.get('data', []))} items")
                
                # Step 2: Create source-specific test generator using factory pattern
                try:
                    generator = TestGeneratorFactory.create_generator(source_id, source_data_response)
                    print(f"[TEST GENERATION] [OK] Created {generator.source_type} test generator ({type(generator).__name__})")
                except ValueError as e:
                    print(f"[TEST GENERATION] [ERROR] Unsupported source: {source_id} - {e}")
                    generation_errors.append({
                        'source': source_id,
                        'error': f'Unsupported source type: {str(e)}'
                    })
                    continue
                
                # Step 3: Generate source-specific tests using ACTUAL API data
                # AI Mode: Generate exhaustive tests based on selected checklist items
                # Basic Mode: Generate standard comprehensive tests
                if generation_mode == 'ai' and test_type_details:
                    print(f"[TEST GENERATION] 🤖 AI MODE: Generating exhaustive tests based on {len(test_type_details)} test types with checklists")
                    source_tests = generator.generate_exhaustive_checklist_tests(test_type_details)
                    print(f"[TEST GENERATION] Generated {len(source_tests)} AI-enhanced exhaustive tests for {source_id}")
                else:
                    print(f"[TEST GENERATION] 📋 BASIC MODE: Generating standard comprehensive tests")
                    source_tests = generator.generate_all_tests()
                    print(f"[TEST GENERATION] Generated {len(source_tests)} standard tests for {source_id}")
                
                print(f"[TEST GENERATION] Test breakdown - Positive: {len([t for t in source_tests if t.test_type == 'Positive'])}, Negative: {len([t for t in source_tests if t.test_type == 'Negative'])}")
                
                # Step 4: Validate no cross-source leakage
                is_valid = TestGeneratorFactory.validate_no_cross_source_leakage(
                    source_tests, 
                    generator.source_type
                )
                
                if not is_valid:
                    print(f"[TEST GENERATION] [WARNING]  Cross-source leakage detected in {source_id} tests")
                
                # Step 5: Convert to API response format
                for test in source_tests:
                    test_dict = test.to_dict()
                    # Add backwards-compatible fields for UI
                    test_dict.update({
                        'id': test.tc_id,
                        'name': f"{test.category}: {test.test_case[:50]}",
                        'type': test.test_type.lower(),
                        'type_name': test.test_type,
                        'description': test.test_case,
                        'expected': test.expected_result,
                        'priority': test.priority,
                        'source_system': source_id,
                        'source_id': source_id,
                        'query_used': description
                    })
                    all_generated_tests.append(test_dict)
                
            except Exception as e:
                print(f"[TEST GENERATION] [ERROR] Error generating tests for {source_id}: {e}")
                import traceback
                traceback.print_exc()
                generation_errors.append({
                    'source': source_id,
                    'error': str(e)
                })
        
        # Prepare comprehensive summary
        source_breakdown = {}
        for test in all_generated_tests:
            source = test.get('source_id', 'unknown')
            source_breakdown[source] = source_breakdown.get(source, 0) + 1
        
        category_breakdown = {}
        for test in all_generated_tests:
            category = test.get('category', 'Unknown')
            category_breakdown[category] = category_breakdown.get(category, 0) + 1
        
        summary = {
            'total_tests': len(all_generated_tests),
            'by_source': source_breakdown,
            'by_category': category_breakdown,
            'by_test_type': {
                'Positive': len([t for t in all_generated_tests if t.get('test_type') == 'Positive']),
                'Negative': len([t for t in all_generated_tests if t.get('test_type') == 'Negative'])
            },
            'sources_processed': source_ids,
            'errors': generation_errors if generation_errors else None
        }
        
        print(f"\n[TEST GENERATION] [OK] Complete: {len(all_generated_tests)} tests generated")
        print(f"[TEST GENERATION] Breakdown by source: {source_breakdown}")
        print(f"[TEST GENERATION] Breakdown by category: {category_breakdown}")
        
        return {
            'success': True,
            'generated': len(all_generated_tests),
            'test_cases': all_generated_tests,
            'summary': summary,
            'message': f'Successfully generated {len(all_generated_tests)} source-specific test cases',
            'timestamp': datetime.now().isoformat(),
            'generation_method': 'source_specific_strategy_pattern'
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating tests: {str(e)}")

@app.post("/api/tests/generate-detailed")
async def generate_detailed_tests(request: Dict[str, Any] = Body(...)):
    """
    Generate detailed test cases based on category, objective, and checklist
    
    Request body:
    - category: Test category
    - objective: Test objective
    - checklist_item: Checklist item to validate
    """
    try:
        category = request.get('category', 'General')
        objective = request.get('objective', '')
        checklist_item = request.get('checklist_item', '')
        
        # Generate detailed test scenarios (positive and negative)
        detailed_tests = []
        
        # Generate positive test cases
        for i in range(3):
            steps_list = [
                f'Prepare valid test data for {category}',
                f'Execute: {checklist_item[:80] if checklist_item else "validation steps"}',
                'Validate expected behavior',
                'Verify results match criteria'
            ]
            
            test_case = {
                'id': f'DT-POS-{i+1:03d}',
                'tc_id': f'DT-POS-{i+1:03d}',
                'scenario': f'Positive Test {i+1}: {category}',
                'test_type': 'Positive',
                'category': category,
                'checklist_item': checklist_item or f'Validation item for {category}',
                'description': f'Validate that {objective[:100] if objective else category} works correctly for valid inputs',
                'preconditions': [
                    'System is operational',
                    'Test data is prepared',
                    'All dependencies are available'
                ],
                'steps': steps_list,
                'high_level_steps': '\n'.join([f'{idx+1}. {step}' for idx, step in enumerate(steps_list)]),
                'sample_test_data': f'Valid test data set for {category} - includes typical user scenarios, edge cases within valid range, and boundary conditions',
                'expected_result': f'System successfully handles valid scenario for {category}. All validations pass without errors.',
                'priority': 'high' if i == 0 else 'medium',
                'estimated_time': '5-10 minutes'
            }
            detailed_tests.append(test_case)
        
        # Generate negative test cases
        for i in range(2):
            steps_list = [
                f'Prepare invalid/edge case data for {category}',
                f'Execute: {checklist_item[:80] if checklist_item else "validation steps"}',
                'Validate error handling',
                'Verify appropriate error messages are displayed'
            ]
            
            test_case = {
                'id': f'DT-NEG-{i+1:03d}',
                'tc_id': f'DT-NEG-{i+1:03d}',
                'scenario': f'Negative Test {i+1}: {category}',
                'test_type': 'Negative',
                'category': category,
                'checklist_item': checklist_item or f'Error handling for {category}',
                'description': f'Validate error handling for {objective[:100] if objective else category} with invalid inputs',
                'preconditions': [
                    'System is operational',
                    'Invalid test data is prepared'
                ],
                'steps': steps_list,
                'high_level_steps': '\n'.join([f'{idx+1}. {step}' for idx, step in enumerate(steps_list)]),
                'sample_test_data': f'Invalid test data for {category} - includes null values, out-of-range inputs, malformed data, and security test cases',
                'expected_result': f'System gracefully handles invalid inputs with proper error messages. No system crashes or data corruption.',
                'priority': 'medium',
                'estimated_time': '5-10 minutes'
            }
            detailed_tests.append(test_case)
        
        # Prepare summary
        positive_count = len([t for t in detailed_tests if t['test_type'] == 'Positive'])
        negative_count = len([t for t in detailed_tests if t['test_type'] == 'Negative'])
        
        summary = {
            'positive': positive_count,
            'negative': negative_count,
            'total': len(detailed_tests),
            'category': category
        }
        
        return {
            'success': True,
            'generated': len(detailed_tests),
            'test_cases': detailed_tests,
            'summary': summary,
            'message': f'Generated {len(detailed_tests)} detailed test scenarios for {category}',
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating detailed tests: {str(e)}")

# ============================================
# DYNAMIC RAG TEST GENERATION (Context-Aware)
# ============================================

@app.post("/api/tests/generate-dynamic")
async def generate_dynamic_tests(request: Dict[str, Any] = Body(...)):
    """
    🎯 DYNAMIC RAG ENGINE - Context-Aware Test Generation
    
    Generates tests ONLY from:
    1. Selected files (strict file filtering)
    2. Selected categories (only requested test types)
    3. Actual file content (context-grounded)
    
    Request body:
        - selected_files: List of file dictionaries with metadata
        - selected_categories: List of category names
        - strict_mode: Boolean (default: True)
        - max_tests_per_file: Integer (default: 10)
        - description: Optional user prompt
        
    Returns:
        - success: Boolean
        - test_cases: List of context-aware tests
        - summary: Detailed generation statistics
        - traceability: File → test mapping
    """
    try:
        from dynamic_rag_engine import get_dynamic_rag_engine
        
        # Extract parameters
        selected_files = request.get('selected_files', request.get('selected_file_details', []))
        selected_categories = request.get('selected_categories', request.get('test_type_ids', []))
        strict_mode = request.get('strict_mode', request.get('strict_selection_mode', True))
        max_tests = request.get('max_tests_per_file', 10)
        description = request.get('description', '')
        source_ids = request.get('source_ids', [])
        
        # Logging
        print(f"\n{'='*90}")
        print(f"🚀 DYNAMIC RAG ENGINE - Context-Aware Generation Started")
        print(f"{'='*90}")
        print(f"[DYNAMIC RAG] Mode: {'STRICT (Selected files only)' if strict_mode else 'FLEXIBLE (All files)'}")
        print(f"[DYNAMIC RAG] Files Selected: {len(selected_files)}")
        print(f"[DYNAMIC RAG] Categories Selected: {len(selected_categories)}")
        print(f"[DYNAMIC RAG] Max Tests/File: {max_tests}")
        print(f"[DYNAMIC RAG] Description: {description[:100] if description else 'None'}")
        
        if selected_files:
            file_names = [f.get('name', 'Unknown') for f in selected_files[:5]]
            print(f"[DYNAMIC RAG] Sample Files: {', '.join(file_names)}{'...' if len(selected_files) > 5 else ''}")
        
        if selected_categories:
            print(f"[DYNAMIC RAG] Categories: {', '.join(selected_categories[:10])}")
        
        print(f"{'='*90}\n")
        
        # Map category IDs to names if needed
        category_mapping = {
            'functional': 'functional',
            'positive': 'positive',
            'negative': 'negative',
            'security': 'security',
            'performance': 'performance',
            'edge': 'edge',
            'integration': 'integration',
            'boundary': 'edge',
            'smoke': 'functional',
            'regression': 'functional'
        }
        
        # Normalize categories
        normalized_categories = []
        for cat in selected_categories:
            cat_lower = str(cat).lower()
            normalized = category_mapping.get(cat_lower, cat_lower)
            if normalized not in normalized_categories:
                normalized_categories.append(normalized)
        
        if not normalized_categories:
            print("[DYNAMIC RAG] [WARNING] No valid categories found, using default: functional")
            normalized_categories = ['functional']
        
        print(f"[DYNAMIC RAG] Normalized Categories: {normalized_categories}\n")
        
        # Get Dynamic RAG Engine
        engine = get_dynamic_rag_engine()
        
        # CORE GENERATION
        result = engine.generate_tests(
            selected_files=selected_files,
            selected_categories=normalized_categories,
            strict_mode=strict_mode,
            max_tests_per_file=max_tests
        )
        
        # Check result
        if not result['success']:
            print(f"[DYNAMIC RAG] [ERROR] Generation failed: {result.get('error')}")
            return {
                'success': False,
                'error': result.get('error'),
                'test_cases': [],
                'summary': {'total': 0},
                'message': result.get('error')
            }
        
        # Transform to backend format for UI compatibility
        transformed_tests = []
        for test in result['test_cases']:
            transformed_test = {
                # Core fields
                'id': test['test_id'],
                'tc_id': test['test_id'],
                'test_id': test['test_id'],
                
                # Test details
                'name': test['title'],
                'title': test['title'],
                'objective': test['objective'],
                'category': test['category'],
                'test_type': test['test_type'],
                'type_name': test['test_type'],
                'type': test['test_type'].lower(),
                
                # Test execution
                'preconditions': test['preconditions'],
                'steps': test['test_steps'],
                'high_level_steps': '\n'.join([f'{i+1}. {step}' for i, step in enumerate(test['test_steps'])]),
                'test_data': test['test_data'],
                'sample_test_data': json.dumps(test['test_data'], indent=2),
                'expected_result': test['expected_result'],
                'expected': test['expected_result'],
                
                # Metadata
                'priority': test['priority'],
                'tags': test['tags'],
                'estimated_time': test['traceability'].get('estimated_time', '5-10 minutes'),
                
                # Traceability (KEY FEATURE!)
                'source_files': test['source_files'],
                'source_context': test['source_context'],
                'traceability': test['traceability'],
                
                # Timestamps
                'generated_at': test['generated_at'],
                'timestamp': test['generated_at'],
                
                # Description
                'description': test['objective'],
                'test_case': test['title']
            }
            transformed_tests.append(transformed_test)
        
        # Enhanced summary with traceability
        summary = result['summary']
        summary['generation_method'] = 'dynamic_rag_context_aware'
        summary['strict_mode'] = strict_mode
        summary['file_to_test_mapping'] = summary.get('by_source_file', {})
        
        # Success logging
        print(f"\n{'='*90}")
        print(f"✅ DYNAMIC RAG ENGINE - Generation Complete")
        print(f"{'='*90}")
        print(f"[DYNAMIC RAG] Total Tests Generated: {len(transformed_tests)}")
        print(f"[DYNAMIC RAG] Files Processed: {summary.get('total_files_processed', 0)}")
        print(f"[DYNAMIC RAG] Categories Processed: {summary.get('total_categories', 0)}")
        print(f"[DYNAMIC RAG] Coverage Indicator: {summary.get('coverage_indicator', 'N/A')}")
        print(f"[DYNAMIC RAG] Test Breakdown:")
        for category, count in summary.get('by_category', {}).items():
            print(f"  - {category}: {count} tests")
        print(f"[DYNAMIC RAG] File Coverage:")
        for file, count in summary.get('by_source_file', {}).items():
            print(f"  - {file}: {count} tests")
        print(f"{'='*90}\n")
        
        return {
            'success': True,
            'generated': len(transformed_tests),
            'test_cases': transformed_tests,
            'summary': summary,
            'message': f'✅ Generated {len(transformed_tests)} context-aware tests from {summary.get("total_files_processed", 0)} files',
            'timestamp': datetime.now().isoformat(),
            'generation_method': 'dynamic_rag_context_aware',
            'traceability': {
                'files_to_tests': summary.get('by_source_file', {}),
                'categories_to_tests': summary.get('by_category', {}),
                'total_coverage': summary.get('coverage_indicator', '0%')
            }
        }
    
    except Exception as e:
        import traceback
        print(f"\n[DYNAMIC RAG] [ERROR] Exception occurred:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error in dynamic RAG generation: {str(e)}")

# ============================================
# CONTENT-BASED TEST GENERATION (NEW!)
# ============================================

@app.post("/api/tests/generate-content-based")
async def generate_content_based_tests(request: Dict[str, Any] = Body(...)):
    """
    🎯 CONTENT-BASED TEST GENERATION
    
    Generates tests based on DOCUMENT CONTENT/TOPICS,
    not about file retrieval or system testing.
    
    Example:
        - File: "Login_Testing_Guide.docx"
        - Generates: Login test cases, authentication tests
        - NOT: SharePoint file retrieval tests
    
    Request body:
        - selected_files: List of file dictionaries
        - selected_categories: List of category names
        - description: Optional context
    """
    try:
        from content_based_test_generator import generate_content_based_tests
        
        # Extract parameters
        selected_files = request.get('selected_file_details', request.get('selected_files', []))
        selected_categories = request.get('test_type_ids', request.get('selected_categories', []))
        description = request.get('description', '')
        
        print(f"\n{'='*90}")
        print(f"📄 CONTENT-BASED TEST GENERATION")
        print(f"{'='*90}")
        print(f"[CONTENT] Files: {len(selected_files)}")
        print(f"[CONTENT] Categories: {selected_categories}")
        
        if selected_files:
            file_names = [f.get('name', 'Unknown') for f in selected_files[:5]]
            print(f"[CONTENT] File names: {', '.join(file_names)}{'...' if len(selected_files) > 5 else ''}")
        
        # Validate inputs
        if not selected_files:
            return {
                'success': False,
                'error': 'No files selected. Please select at least one document.',
                'test_cases': [],
                'summary': {'total': 0}
            }
        
        # Generate content-based tests
        result = generate_content_based_tests(
            files=selected_files,
            categories=selected_categories
        )
        
        # Transform tests to match UI format
        transformed_tests = []
        for test in result['test_cases']:
            transformed_test = {
                # Core fields
                'id': test['test_id'],
                'tc_id': test['test_id'],
                'test_id': test['test_id'],
                
                # Test details
                'name': test['title'],
                'title': test['title'],
                'objective': test['objective'],
                'category': test['category'],
                'test_type': test['test_type'],
                'type_name': test['test_type'],
                'type': test['test_type'].lower(),
                
                # Test execution
                'preconditions': test['preconditions'],
                'steps': test['test_steps'],
                'high_level_steps': '\n'.join([f"{i+1}. {step}" for i, step in enumerate(test['test_steps'])]),
                'test_data': test['test_data'],
                'sample_test_data': str(test['test_data']),
                'expected_result': test['expected_result'],
                'expected': test['expected_result'],
                
                # Metadata
                'priority': test['priority'],
                'tags': test['tags'],
                'estimated_time': '5-10 minutes',
                
                # Source tracking
                'source_document': test['source_document'],
                'topic': test['topic'],
                'source_type': 'content_based',
                
                # Description
                'description': test['objective'],
                'test_case': test['title']
            }
            transformed_tests.append(transformed_test)
        
        print(f"\n✅ Generated {len(transformed_tests)} content-based tests")
        print(f"[CONTENT] Topics: {result['summary'].get('by_topic', {})}")
        print(f"[CONTENT] Test types: {result['summary'].get('by_test_type', {})}")
        print(f"{'='*90}\n")
        
        return {
            'success': True,
            'generated': len(transformed_tests),
            'test_cases': transformed_tests,
            'summary': result['summary'],
            'message': f'✅ Generated {len(transformed_tests)} content-aware tests',
            'timestamp': datetime.now().isoformat(),
            'generation_method': 'content_based_topic_inference'
        }
    
    except Exception as e:
        import traceback
        print(f"\n[CONTENT] [ERROR] Exception occurred:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error in content-based generation: {str(e)}")

# ============================================
# INTEGRATED TEST GENERATION (Source + Category + Checklist)
# ============================================

@app.post("/api/tests/generate-integrated")
async def generate_integrated_tests(request: Dict[str, Any] = Body(...)):
    """
    🎯 INTEGRATED TEST GENERATION
    
    This is the COMPLETE FLOW that combines:
    1. Selected Data Sources (files/folders from SharePoint, Jira, ADO, GitHub)
    2. Selected Test Types (Retrieval Accuracy, Security, etc.)
    3. Validation Checklists (specific items to verify)
    
    This endpoint implements: Source → Category → Checklist → Test Case
    
    Request body example:
    {
      "selected_sources": [
        {
          "type": "SharePoint",
          "files": [
            {"name": "Software Testing Training.docx", "path": "/docs/training.docx"}
          ]
        }
      ],
      "selected_test_types": ["cat01", "cat02"],
      "category_checklist": {
        "cat01": [
          {
            "item": "Correct document retrieval",
            "validation": "Verify retriever returns relevant documents for a query",
            "expected": "Validation successful"
          }
        ]
      },
      "additional_context": "Optional custom description"
    }
    """
    try:
        from integrated_test_generator import IntegratedTestGenerator
        import json
        
        # Check if Ollama is available
        try:
            from services.ollama_client import get_ollama_client
            ollama_test = get_ollama_client()
            print(f"[INFO] Starting AI-powered test generation")
        except Exception as e:
            print(f"[INFO] Ollama unavailable, using template generation")
        
        # Log request summary
        print(f"[INFO] Request: {len(request.get('selected_sources', []))} sources, {len(request.get('selected_test_types', []))} categories")
        
        # Extract parameters
        selected_sources = request.get('selected_sources', [])
        selected_test_types = request.get('selected_test_types', [])
        category_checklist = request.get('category_checklist', {})
        additional_context = request.get('additional_context', request.get('description', ''))
        count = request.get('count', 5)  # 🎯 NEW: Limit number of tests per category
        
        # Validate prompt
        
        # Check if prompt is meaningful
        if not additional_context or len(additional_context.strip()) < 5:
            return {
                'success': False,
                'error': 'Invalid prompt',
                'test_cases': [],
                'metadata': {},
                'message': '❌ Please provide a meaningful test scenario (minimum 5 characters). Example: "Validate user login with invalid credentials" or "Test data extraction from training documents"'
            }
        
        # Check if prompt is just numbers or single character repeated
        prompt_clean = additional_context.strip()
        if prompt_clean.isdigit() or len(set(prompt_clean)) == 1:
            return {
                'success': False,
                'error': 'Meaningless prompt',
                'test_cases': [],
                'metadata': {},
                'message': '❌ Please provide a meaningful test scenario. Single characters or numbers are not valid. Example: "Validate SharePoint document retrieval accuracy"'
            }
        
        # Check if prompt is too generic (common placeholder text)
        generic_prompts = ['test', 'abc', 'xyz', '123', 'asdf', 'qwerty', 'aaa', 'bbb']
        if prompt_clean.lower() in generic_prompts:
            return {
                'success': False,
                'error': 'Generic prompt',
                'test_cases': [],
                'metadata': {},
                'message': '❌ Please provide a specific test scenario. Generic text is not valid. Example: "Test document indexing and embedding generation for DOCX files"'
            }
        
        # Detect intent
        from integrated_test_generator import IntentDetector
        intent_info = IntentDetector.detect(additional_context)
        
        # Validate inputs
        total_files = sum(len(source.get('files', [])) for source in selected_sources)
        print(f"[INFO] Generating tests: {total_files} files, {len(selected_test_types)} categories, {count} tests/category")
        
        # Validate inputs
        if not selected_sources:
            return {
                'success': False,
                'error': 'No data sources selected. Please select files or folders.',
                'test_cases': [],
                'metadata': {}
            }
        
        if not selected_test_types:
            return {
                'success': False,
                'error': 'No test types selected. Please select at least one category.',
                'test_cases': [],
                'metadata': {}
            }
        
        if not category_checklist:
            return {
                'success': False,
                'error': 'No checklists provided. Please ensure test types have validation checklists.',
                'test_cases': [],
                'metadata': {}
            }
        
        # Fetch document content from SharePoint
        for source in selected_sources:
            if source.get('type') == 'SharePoint':
                files = source.get('files', [])
                
                # Get SharePoint configuration
                if 'sharepoint' not in sharepoint_connections:
                    print(f"[CONTENT] ⚠️ No SharePoint connection configured")
                    continue
                
                sp_config = sharepoint_connections['sharepoint']
                
                try:
                    # Get OAuth credentials
                    tenant_id = sp_config.get('tenant_id')
                    client_id = sp_config.get('client_id')
                    client_secret = sp_config.get('client_secret')
                    site_url = sp_config.get('site_url')
                    
                    if not all([tenant_id, client_id, client_secret, site_url]):
                        print(f"[CONTENT] ⚠️ Missing SharePoint OAuth credentials")
                        continue
                    
                    # Get Graph API token
                    token = get_sharepoint_graph_token(tenant_id, client_id, client_secret)
                    
                    # Resolve site and get drives
                    site_data = resolve_sharepoint_site(token, site_url)
                    site_id = site_data.get('id')
                    drives = list_sharepoint_drives(token, site_id)
                    
                    if not drives:
                        print(f"[CONTENT] ⚠️ No document libraries found")
                        continue
                    
                    # Use first drive (usually "Documents")
                    drive_id = drives[0].get('id')
                    
                    # Process each file
                    for file_info in files:
                        try:
                            file_name = file_info.get('name', '')
                            file_path = file_info.get('path', '')
                            file_ext = file_info.get('extension', '').lower()
                            
                            # Clean path (remove leading slash if present)
                            clean_path = file_path.lstrip('/')
                            
                            # Graph API endpoint for file content
                            content_url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root:/{clean_path}:/content"
                            
                            # Download file content
                            headers = {'Authorization': f'Bearer {token}'}
                            response = requests.get(content_url, headers=headers)
                            
                            if response.status_code != 200:
                                file_info['content'] = f"[Error: HTTP {response.status_code}]"
                                continue
                            
                            # Extract text based on file type
                            content_text = ""
                            
                            if file_ext in ['txt', 'md']:
                                content_text = response.content.decode('utf-8', errors='ignore')
                            
                            elif file_ext == 'docx':
                                # Save to temp file and extract
                                import tempfile
                                import os
                                
                                with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
                                    tmp_file.write(response.content)
                                    tmp_path = tmp_file.name
                                
                                try:
                                    # Try docx2txt first (simpler)
                                    try:
                                        import docx2txt
                                        content_text = docx2txt.process(tmp_path)
                                    except ImportError:
                                        # Fallback to python-docx
                                        from docx import Document
                                        doc = Document(tmp_path)
                                        content_text = '\n'.join([para.text for para in doc.paragraphs])
                                finally:
                                    os.unlink(tmp_path)
                            
                            elif file_ext == 'pdf':
                                # 📄 CITATION-AWARE: Extract PDF with page tracking
                                import tempfile
                                import os
                                
                                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                                    tmp_file.write(response.content)
                                    tmp_path = tmp_file.name
                                
                                try:
                                    from PyPDF2 import PdfReader
                                    reader = PdfReader(tmp_path)
                                    
                                    # Extract with page metadata
                                    pages_data = []
                                    for page_num, page in enumerate(reader.pages, start=1):
                                        page_text = page.extract_text()
                                        if page_text:
                                            pages_data.append({
                                                'page_number': page_num,
                                                'content': page_text
                                            })
                                    
                                    # Store structured page data for citations
                                    file_info['pages'] = pages_data
                                    
                                    # Also store concatenated text for backward compatibility
                                    content_text = '\n'.join([p['content'] for p in pages_data])
                                finally:
                                    os.unlink(tmp_path)
                            
                            elif file_ext == 'docx':
                                # 📄 CITATION-AWARE: Extract DOCX with section tracking
                                import tempfile
                                import os
                                
                                with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
                                    tmp_file.write(response.content)
                                    tmp_path = tmp_file.name
                                
                                try:
                                    from docx import Document
                                    doc = Document(tmp_path)
                                    
                                    # Extract with paragraph tracking (approximate pages)
                                    sections_data = []
                                    current_section = []
                                    char_count = 0
                                    page_num = 1
                                    
                                    for para in doc.paragraphs:
                                        text = para.text
                                        current_section.append(text)
                                        char_count += len(text)
                                        
                                        # Approximate page break (~3000 chars per page)
                                        if char_count >= 3000:
                                            sections_data.append({
                                                'page_number': page_num,
                                                'content': '\n'.join(current_section)
                                            })
                                            page_num += 1
                                            current_section = []
                                            char_count = 0
                                    
                                    # Add remaining content
                                    if current_section:
                                        sections_data.append({
                                            'page_number': page_num,
                                            'content': '\n'.join(current_section)
                                        })
                                    
                                    file_info['pages'] = sections_data
                                    content_text = '\n'.join([s['content'] for s in sections_data])
                                finally:
                                    os.unlink(tmp_path)
                            
                            else:
                                content_text = f"[Content extraction not supported for {file_ext} files]"
                            
                            # Store content in file_info
                            file_info['content'] = content_text
                            
                        except Exception as file_error:
                            file_info['content'] = f"[Error: {str(file_error)}]"
                
                except Exception as e:
                    pass
        
        # 🤖 ENHANCED DOCUMENT ANALYSIS: Use OpenAI to understand document structure
        if ENHANCED_ANALYZER_AVAILABLE:
            print("\n[ENHANCED ANALYSIS] Starting AI-powered document analysis...")
            try:
                analyzer = get_document_analyzer()
                
                for source in selected_sources:
                    files = source.get('files', [])
                    for file_info in files:
                        if isinstance(file_info, dict):
                            file_name = file_info.get('name', 'Unknown')
                            pages_data = file_info.get('pages', [])
                            file_content = file_info.get('content', '')
                            
                            # Only analyze if we have content
                            if file_content and not file_content.startswith('[Error:'):
                                print(f"[ENHANCED ANALYSIS] Analyzing {file_name}...")
                                
                                # Analyze document structure
                                analysis = analyzer.analyze_document_structure(
                                    file_name=file_name,
                                    pages_data=pages_data if pages_data else [{'page_number': 1, 'content': file_content}],
                                    analysis_depth='medium'  # Can be 'quick', 'medium', or 'deep'
                                )
                                
                                # Store analysis in file_info for test generation
                                file_info['ai_analysis'] = analysis.get('analysis', {})
                                
                                if analysis.get('success'):
                                    print(f"[ENHANCED ANALYSIS] ✅ {file_name}: {analysis.get('method', 'unknown')}")
                                    if 'main_topics' in analysis.get('analysis', {}):
                                        topics = analysis['analysis']['main_topics']
                                        print(f"[ENHANCED ANALYSIS]    Topics: {', '.join(topics[:3])}")
                                else:
                                    print(f"[ENHANCED ANALYSIS] ⚠️  {file_name}: Basic analysis only")
                
                print("[ENHANCED ANALYSIS] Document analysis complete\n")
                
            except Exception as e:
                print(f"[ENHANCED ANALYSIS] ⚠️  Analysis failed: {str(e)}")
                print("[ENHANCED ANALYSIS] Continuing with standard generation")
        
        # 🚀 RAG PIPELINE: Index documents into vector store WITH CITATIONS
        print("[RAG] Starting citation-aware document indexing pipeline...")
        try:
            from services.vector_store import get_vector_store
            import hashlib
            
            vector_store = get_vector_store()
            
            # Process each document
            for source in selected_sources:
                files = source.get('files', [])
                for file_info in files:
                    if isinstance(file_info, dict):
                        file_name = file_info.get('name', 'Unknown')
                        file_content = file_info.get('content', '')
                        pages_data = file_info.get('pages', [])  # 📄 NEW: Page-aware data
                        
                        # Only index if content is valid (not error message)
                        if file_content and not file_content.startswith('[Error:'):
                            # Generate unique document ID
                            doc_id = hashlib.md5(file_name.encode()).hexdigest()
                            
                            # 📄 CITATION-AWARE: Chunk with page metadata
                            if pages_data:
                                # Process page-by-page for accurate citations
                                all_chunks = []
                                for page_data in pages_data:
                                    page_num = page_data['page_number']
                                    page_content = page_data['content']
                                    
                                    # Chunk each page
                                    page_chunks = vector_store.chunk_document(
                                        text=page_content,
                                        metadata={
                                            'filename': file_name,
                                            'source_type': source.get('type', 'Unknown'),
                                            'file_path': file_info.get('path', ''),
                                            'page_number': page_num  # 📄 CITATION KEY
                                        }
                                    )
                                    all_chunks.extend(page_chunks)
                                
                                print(f"[RAG Citations] Indexed {file_name}: {len(all_chunks)} chunks across {len(pages_data)} pages")
                            else:
                                # Fallback: Chunk entire document (no page info)
                                all_chunks = vector_store.chunk_document(
                                    text=file_content,
                                    metadata={
                                        'filename': file_name,
                                        'source_type': source.get('type', 'Unknown'),
                                        'file_path': file_info.get('path', ''),
                                        'page_number': 'N/A'
                                    }
                                )
                                print(f"[RAG] Indexed {file_name}: {len(all_chunks)} chunks (no page tracking)")
                            
                            # Create embeddings and store in ChromaDB
                            vector_store.create_vector_store(all_chunks, doc_id)
            
            print("[RAG Citations] Document indexing complete with source attribution")
        
        except Exception as e:
            print(f"[RAG] Vector indexing failed (falling back to naive approach): {e}")
        
        # Initialize generator with phi3 (faster than llama3)
        generator = IntegratedTestGenerator(model="phi3")
        
        # Generate tests
        result = generator.generate_tests(
            selected_sources=selected_sources,
            selected_test_types=selected_test_types,
            category_checklist=category_checklist,
            additional_context=additional_context,
            count=count  # 🎯 NEW: Limit tests per category
        )
        
        # 🔥 DEBUG: Log generation result metadata
        print(f"\n[INTEGRATED] ✅ Generation returned!")
        print(f"[INTEGRATED] Generation method: {result.get('metadata', {}).get('generation_method', 'unknown')}")
        print(f"[INTEGRATED] Model used: {result.get('metadata', {}).get('model_used', 'N/A')}")
        print(f"[INTEGRATED] Test cases returned: {len(result.get('test_cases', []))}")
        
        # 🎯 Category ID to Name mapping - COMPLETE LIST (matches frontend TEST_TYPES)
        category_names = {
            'cat01': 'Retrieval Accuracy Testing',
            'cat02': 'Response Generation Testing',
            'cat03': 'User Interaction',
            'cat04': 'Security',
            'cat05': 'RBAC for multiple sources',
            'cat06': 'Vague Query Handling',
            'cat07': 'Agent Behaviour',
            'cat08': 'AI Quality',
            'cat09': 'Compliance',
            'cat10': 'Conversation History',
            'cat11': 'End-to-End Workflow',
            'cat12': 'Grounding & Citations',
            'cat13': 'Guardrails',
            'cat14': 'Hallucination Testing',
            'cat15': 'Internationalization',
            'cat16': 'Knowledge Base & Data Layer',
            'cat17': 'LLM Response Generation Testing',
            'cat18': 'Multimodal',
            'cat19': 'Ai Observability - Audit/Logging',
            'cat20': 'Performance',
            'cat21': 'Prompt Injection Validation',
            'cat22': 'Integration',
            'cat23': 'Persona-Based Prompting'
        }
        
        # 🔄 LEGACY CATEGORY MAPPING - Maps old category names to new standardized names
        legacy_category_map = {
            # Old test_cases.json categories → New TEST_TYPES categories
            'Authentication': 'Security',
            'Document Retrieval': 'Retrieval Accuracy Testing',
            # Keep Error Handling as its own category (don't map to Guardrails)
            'Error Handling': 'Error Handling',
            'Error Detection': 'Error Handling',
            'Error Handling and Error Detection': 'Error Handling',
            'Tool failure handling': 'Error Handling',
            'Exception Handling': 'Error Handling',
            'Cognitive Search': 'Retrieval Accuracy Testing',
            'Embeddings': 'Knowledge Base & Data Layer',
            'Blob Storage': 'Knowledge Base & Data Layer',
            'Issue Retrieval': 'Retrieval Accuracy Testing',
            'API Endpoints': 'Integration',
            'API Security': 'Security',
            'RAG Pipeline': 'End-to-End Workflow',
            'Vector Store': 'Knowledge Base & Data Layer',
            'Security and Access Control': 'Security',
            'Functional': 'End-to-End Workflow',
            # Add direct pass-through for new categories
            'Retrieval Accuracy Testing': 'Retrieval Accuracy Testing',
            'Response Generation Testing': 'Response Generation Testing',
            'User Interaction': 'User Interaction',
            'Security': 'Security',
            'RBAC for multiple sources': 'RBAC for multiple sources',
            'Vague Query Handling': 'Vague Query Handling',
            'Agent Behaviour': 'Agent Behaviour',
            'AI Quality': 'AI Quality',
            'Compliance': 'Compliance',
            'Conversation History': 'Conversation History',
            'End-to-End Workflow': 'End-to-End Workflow',
            'Grounding & Citations': 'Grounding & Citations',
            'Guardrails': 'Guardrails',
            'Hallucination Testing': 'Hallucination Testing',
            'Internationalization': 'Internationalization',
            'Knowledge Base & Data Layer': 'Knowledge Base & Data Layer',
            'LLM Response Generation Testing': 'LLM Response Generation Testing',
            'Multimodal': 'Multimodal',
            'Ai Observability - Audit/Logging': 'Ai Observability - Audit/Logging',
            'Performance': 'Performance',
            'Prompt Injection Validation': 'Prompt Injection Validation',
            'Integration': 'Integration',
            'Persona-Based Prompting': 'Persona-Based Prompting'
        }
        
        # Transform tests to match UI format
        transformed_tests = []
        for test in result['test_cases']:
            # 🔥 DEBUG: Print first test case to verify split
            if len(transformed_tests) == 0:
                print(f"\n🔍 DEBUG - First test case from generator:")
                print(f"  test_scenario: {test.get('test_scenario', 'MISSING')}")
                print(f"  description: {test.get('description', 'MISSING')}")
                print(f"  test_item: {test.get('test_item', 'MISSING')}")
                print(f"  category: {test.get('category', 'MISSING')}")
                print(f"  All keys: {list(test.keys())}\n")
            
            # 🔥 Use hierarchical source (SharePoint → Folder → File)
            hierarchical_source = test.get('source_hierarchy', test.get('source', f"{test.get('source_file', 'Unknown')}"))
            
            # 🔥 Get the actual test type (Positive/Negative/Boundary)
            actual_test_type = test.get('test_type', 'Positive')
            
            # 🎯 Get category - map ID to name AND normalize legacy categories
            category_value = test['category']
            # If it's a category ID (cat01-cat23), map to readable name
            if category_value.startswith('cat'):
                category_display_name = category_names.get(category_value, category_value)
            # If it's a legacy category name, map to new standardized name
            elif category_value in legacy_category_map:
                category_display_name = legacy_category_map[category_value]
            # Otherwise use as-is (already a new category name)
            else:
                category_display_name = category_value
            
            # 🤖 Extract document context for this test (for variance generation)
            document_context = ""
            source_file_name = test.get('source_file', '')
            
            # Find the source document and extract context
            for source in selected_sources:
                files = source.get('files', [])
                for file_info in files:
                    if isinstance(file_info, dict) and file_info.get('name') == source_file_name:
                        # Get document content (limited to first 2000 chars for context)
                        file_content = file_info.get('content', '')
                        if file_content and not file_content.startswith('[Error:'):
                            document_context = file_content[:2000]
                            # If we have AI analysis, include key topics
                            if 'ai_analysis' in file_info:
                                ai_analysis = file_info['ai_analysis']
                                if 'main_topics' in ai_analysis:
                                    topics = ', '.join(ai_analysis['main_topics'][:3])
                                    document_context = f"Topics: {topics}\n\n{document_context}"
                        break
                if document_context:
                    break
            
            transformed_test = {
                # Core identifiers
                'id': test['test_id'],
                'tc_id': test['test_id'],
                'test_id': test['test_id'],
                
                # Test details
                'name': f"{test['test_item']} - {test['source_file']}",
                'title': test['test_item'],
                'category': category_display_name,  # 🎯 Use human-readable name
                'test_type': actual_test_type,  # 🔥 Use actual test type (Positive/Negative/Boundary)
                'type_name': actual_test_type,  # 🔥 Use actual test type
                'type': actual_test_type.lower(),  # 🔥 Lowercase for filtering
                
                # Test execution - 🔥 USE CORRECT FIELD MAPPING
                'test_scenario': test.get('test_scenario', ''),  # 🔥 Test Scenario field
                'description': test.get('description', ''),  # 🔥 Test Case field  
                'test_case': test.get('description', ''),
                'objective': test.get('description', ''),
                'steps': test['test_steps'],
                'high_level_steps': '\n'.join([f"{i+1}. {step}" for i, step in enumerate(test['test_steps'])]),
                'test_steps': test['test_steps'],
                'expected_result': test['expected_result'],
                'expected': test['expected_result'],
                
                # Test data
                'sample_test_data': test.get('sample_test_data', test.get('test_data', 'See test steps for details')),
                'test_data': test.get('test_data', test.get('sample_test_data', 'See test steps for details')),
                'sample_data': test.get('sample_test_data', test.get('test_data', 'See test steps for details')),  # 🔥 ADD: Frontend expects this field
                
                # 📄 CITATIONS / GROUNDING (Enterprise Feature)
                'citations': test.get('citations', []),
                'has_citations': test.get('has_citations', False),
                'citation_summary': test.get('citation_summary', 'No citations available'),
                
                # Metadata
                'priority': test['priority'],
                'source_file': test['source_file'],
                'source_document': test['source_file'],
                'source': hierarchical_source,  # 🔥 Hierarchical source (SharePoint → Folder → File)
                'source_hierarchy': hierarchical_source,  # 🔥 Also separate field
                'checklist_reference': test['checklist_reference'],
                
                # Additional fields
                'tags': [category_display_name, test['priority'], 'Integrated'],  # 🎯 Use human-readable category name
                'estimated_time': '5-10 minutes',
                'preconditions': [f"Access to {test['source_file']}"],
                'source_type': hierarchical_source,  # 🔥 Use hierarchical source instead of generic label
                
                # 🤖 DOCUMENT CONTEXT for AI-powered variance generation
                'document_context': document_context,
                'source_name': source_file_name
            }
            
            transformed_tests.append(transformed_test)
        
        # Calculate test type distribution
        test_type_counts = {}
        for test in transformed_tests:
            test_type = test.get('test_type', 'Unknown')
            test_type_counts[test_type] = test_type_counts.get(test_type, 0) + 1
        
        print(f"[INFO] Generated {len(transformed_tests)} tests ({result['coverage_report']['coverage_percentage']:.0f}% coverage)")
        
        return {
            'success': True,
            'generated': len(transformed_tests),
            'test_cases': transformed_tests,
            'metadata': result['metadata'],
            'coverage_report': result['coverage_report'],
            'test_type_distribution': test_type_counts,  # 🔥 NEW: Add test type breakdown
            'message': f'✅ Generated {len(transformed_tests)} tests ({test_type_counts.get("Positive", 0)} Positive, {test_type_counts.get("Negative", 0)} Negative, {test_type_counts.get("Boundary", 0)} Boundary) with {result["coverage_report"]["coverage_percentage"]:.1f}% checklist coverage',
            'timestamp': datetime.now().isoformat(),
            'generation_method': 'integrated_source_category_checklist'
        }
    
    except Exception as e:
        import traceback
        print(f"\n[INTEGRATED] [ERROR] Exception occurred:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error in integrated generation: {str(e)}")

# ============================================
# FILE UPLOAD TEST GENERATION
# ============================================

@app.post("/api/tests/generate-from-file")
async def generate_tests_from_file(
    file: UploadFile = File(...),
    test_depth: str = Form("medium"),
    generation_mode: str = Form("custom"),
    additional_context: str = Form(""),
    selected_test_types: str = Form("[]"),
    category_checklist: str = Form("{}")
):
    """
    📁 FILE UPLOAD TEST GENERATION
    
    Generate test cases directly from an uploaded file (PDF, Word, Excel, CSV, etc.)
    No need for connected data sources - just upload and generate!
    
    Parameters:
    - file: The uploaded file
    - test_depth: basic, medium, or advanced
    - generation_mode: custom or detailed
    - additional_context: Optional custom prompt
    - selected_test_types: JSON array of test type IDs
    - category_checklist: JSON object mapping test type IDs to checklist items
    """
    try:
        import tempfile
        import shutil
        from pathlib import Path
        
        print(f"\n{'='*100}")
        print(f"📁 FILE UPLOAD TEST GENERATION")
        print(f"{'='*100}")
        print(f"[FILE UPLOAD] File: {file.filename}")
        print(f"[FILE UPLOAD] Content Type: {file.content_type}")
        print(f"[FILE UPLOAD] Test Depth: {test_depth}")
        print(f"[FILE UPLOAD] Mode: {generation_mode}")
        print(f"[FILE UPLOAD] Additional Context: {additional_context[:100] if additional_context else 'None'}...")
        
        # Parse selected test types and category checklist
        try:
            test_types = json.loads(selected_test_types) if selected_test_types else []
            checklist_data = json.loads(category_checklist) if category_checklist else {}
        except:
            test_types = []
            checklist_data = {}
        
        print(f"[FILE UPLOAD] Selected Test Types: {test_types}")
        print(f"[FILE UPLOAD] Category Checklist: {list(checklist_data.keys())}")
        for cat_id, items in checklist_data.items():
            print(f"[FILE UPLOAD]   {cat_id}: {len(items)} checklist items")
        
        # Save uploaded file temporarily
        temp_dir = tempfile.mkdtemp()
        file_path = Path(temp_dir) / file.filename
        
        try:
            # Save file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            file_size = os.path.getsize(file_path)
            print(f"[FILE UPLOAD] File saved: {file_path} ({file_size} bytes)")
            
            # Extract file content based on type
            file_extension = file.filename.split('.')[-1].lower()
            file_content = ""
            
            if file_extension in ['txt', 'md']:
                # Plain text files
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    file_content = f.read()
            
            elif file_extension in ['pdf']:
                # PDF files
                try:
                    import PyPDF2
                    with open(file_path, 'rb') as f:
                        pdf_reader = PyPDF2.PdfReader(f)
                        for page in pdf_reader.pages:
                            file_content += page.extract_text()
                except ImportError:
                    file_content = f"[PDF file: {file.filename}] - PyPDF2 not installed for text extraction"
            
            elif file_extension in ['docx', 'doc']:
                # Word documents
                try:
                    import docx
                    doc = docx.Document(file_path)
                    file_content = '\n'.join([para.text for para in doc.paragraphs])
                except ImportError:
                    file_content = f"[Word file: {file.filename}] - python-docx not installed for text extraction"
            
            elif file_extension in ['xlsx', 'xls', 'csv']:
                # Excel/CSV files
                try:
                    import pandas as pd
                    if file_extension == 'csv':
                        df = pd.read_csv(file_path)
                    else:
                        df = pd.read_excel(file_path)
                    file_content = df.to_string()
                except ImportError:
                    file_content = f"[Excel/CSV file: {file.filename}] - pandas not installed for data extraction"
            
            else:
                # Other file types - try to read as text
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        file_content = f.read()
                except:
                    file_content = f"[Binary file: {file.filename}] - Cannot extract text content"
            
            print(f"[FILE UPLOAD] Extracted content length: {len(file_content)} characters")
            print(f"[FILE UPLOAD] Content preview: {file_content[:200]}...")
            
            # Build intelligent prompt from file content
            prompt = f"""
# File Analysis & Test Generation

## Source File
- **Filename**: {file.filename}
- **Type**: {file_extension.upper()}
- **Size**: {file_size} bytes

## File Content Summary
{file_content[:3000]}{'...' if len(file_content) > 3000 else ''}

## Additional Context
{additional_context if additional_context else 'Generate comprehensive test cases that validate key aspects from the actual content of this file.'}

## Test Requirements
- **Test Depth**: {test_depth}
- **Coverage**: Generate test cases based on ACTUAL content from the file
- **Scenarios**: Include positive, negative, edge case scenarios based on the document content
- **Expected Results**: Should reference specific information from the uploaded file
"""
            
            # Use integrated test generator with file as source
            from integrated_test_generator import IntegratedTestGenerator
            
            generator = IntegratedTestGenerator(model="phi3")  # Use phi3 for faster generation
            
            # 🔥 FIX: Pass the actual file content to the test generator
            selected_sources = [{
                'type': 'File Upload',
                'files': [{
                    'name': file.filename, 
                    'path': file.filename, 
                    'extension': file_extension,
                    'content': file_content  # ✅ Include the extracted content!
                }]
            }]
            
            print(f"[FILE UPLOAD] ✅ Passing {len(file_content)} chars of content to test generator")
            
            # Use default test types if none selected
            if not test_types:
                test_types = ['cat01', 'cat02', 'cat03']  # Default categories
            
            # Use the category_checklist sent from frontend
            # If no checklist provided, create a minimal one
            if not checklist_data:
                print("[FILE UPLOAD] No checklist provided, creating minimal checklist")
                checklist_data = {}
                for cat in test_types:
                    checklist_data[cat] = [
                        {'item': f'Validate content from {file.filename}', 
                         'validation': 'Content verification', 
                         'expected': 'Valid'}
                    ]
            
            print(f"[FILE UPLOAD] Using checklist from frontend with {sum(len(items) for items in checklist_data.values())} total items")
            
            # Generate tests
            result = generator.generate_tests(
                selected_sources=selected_sources,
                selected_test_types=test_types,
                category_checklist=checklist_data,
                additional_context=prompt,
                count=5  # 🎯 File upload: limit to 5 tests per category
            )
            
            # Transform tests to match expected format
            transformed_tests = []
            for test in result['test_cases']:
                transformed_test = {
                    'id': test.get('test_id', f'TC-FILE-{len(transformed_tests)+1:04d}'),
                    'category': test.get('category', 'File Upload'),
                    'test_type': test.get('test_type', 'Positive'),  # 🔥 Include test type classification
                    'test_scenario': test.get('test_scenario', ''),
                    'test_case': test.get('description', test.get('test_item', '')),
                    'description': test.get('description', test.get('test_item', '')),
                    'priority': test.get('priority', 'Medium'),
                    'test_steps': test.get('test_steps', []),
                    'steps': test.get('test_steps', []),
                    'expected_result': test.get('expected_result', ''),
                    'expected': test.get('expected_result', ''),
                    'source_file': file.filename,
                    'source': f"File Upload → {file.filename}",
                    'source_document': file.filename,
                    'sample_data': test.get('sample_data', ''),
                    'test_data': test.get('sample_data', ''),
                    'checklist_reference': test.get('checklist_reference', ''),
                    'tags': ['file-upload', file_extension, test.get('category', 'General')],
                    'file_type': file_extension,
                    'type': 'file-upload',
                    'estimated_time': '5-10 minutes',
                    'preconditions': [f"Access to uploaded file: {file.filename}"]
                }
                transformed_tests.append(transformed_test)
            
            print(f"\n✅ Generated {len(transformed_tests)} test cases from uploaded file")
            print(f"{'='*100}\n")
            
            return {
                'success': True,
                'generated': len(transformed_tests),
                'test_cases': transformed_tests,
                'metadata': {
                    'source_type': 'file_upload',
                    'filename': file.filename,
                    'file_type': file_extension,
                    'file_size': file_size,
                    'generation_mode': generation_mode,
                    'test_depth': test_depth
                },
                'message': f'✅ Generated {len(transformed_tests)} test cases from {file.filename}',
                'timestamp': datetime.now().isoformat()
            }
        
        finally:
            # Clean up temp directory
            try:
                shutil.rmtree(temp_dir)
                print(f"[FILE UPLOAD] Cleaned up temp directory: {temp_dir}")
            except:
                pass
    
    except Exception as e:
        import traceback
        print(f"\n[FILE UPLOAD] [ERROR] Exception occurred:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error generating tests from file: {str(e)}")

# ============================================
# OLLAMA LLM INTEGRATION
# ============================================

# Import Ollama services
try:
    from services.ollama_client import get_ollama_client, ModelRegistry
    from services.prompt_builder import PromptBuilder
    from execution.test_executor import get_test_executor
    from evaluation.evaluator import get_evaluator
    OLLAMA_AVAILABLE = True
except ImportError as e:
    OLLAMA_AVAILABLE = False
    print(f"[WARNING] Ollama services not available: {e}")

@app.get("/api/ollama/health")
async def check_ollama_health():
    """
    Check Ollama service health and availability
    
    Returns health status, available models, and configuration
    """
    if not OLLAMA_AVAILABLE:
        return {
            "status": "unavailable",
            "message": "Ollama services not installed. Check services folder.",
            "available": False
        }
    
    try:
        client = get_ollama_client()
        health = client.check_health()
        
        return {
            "status": health.get("status", "unknown"),
            "message": health.get("message", ""),
            "available_models": health.get("available_models", []),
            "current_model": health.get("current_model", "phi3"),
            "model_available": health.get("model_available", False),
            "ollama_enabled": True,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Health check failed: {str(e)}",
            "available": False,
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/ollama/models")
async def list_ollama_models():
    """List all available Ollama models"""
    if not OLLAMA_AVAILABLE:
        raise HTTPException(status_code=503, detail="Ollama services not available")
    
    try:
        client = get_ollama_client()
        models = client.list_models()
        
        # Add recommended models info
        recommended = {
            "test_generation": ModelRegistry.MODELS["test_generation"],
            "fast_execution": ModelRegistry.MODELS["fast_execution"],
            "reasoning": ModelRegistry.MODELS["reasoning"],
            "lightweight": ModelRegistry.MODELS["lightweight"]
        }
        
        return {
            "available_models": models,
            "recommended_models": recommended,
            "current_model": client.model
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing models: {str(e)}")

@app.get("/api/azure-openai/health")
async def check_azure_openai_health():
    """
    Check Azure OpenAI service health and availability
    
    Returns health status and connection test
    """
    try:
        from services.azure_openai_client import is_azure_openai_available, get_azure_openai_client
        
        if not is_azure_openai_available():
            return {
                "status": "unavailable",
                "message": "Azure OpenAI not configured. Set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and AZURE_OPENAI_DEPLOYMENT_NAME in .env",
                "available": False,
                "configured": False
            }
        
        # Test connection
        client = get_azure_openai_client()
        test_result = client.test_connection()
        
        return {
            "status": test_result.get("status", "unknown"),
            "message": test_result.get("message", ""),
            "endpoint": test_result.get("endpoint", ""),
            "deployment": test_result.get("deployment", ""),
            "test_response": test_result.get("test_response", ""),
            "available": test_result.get("status") == "success",
            "configured": True,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": f"Health check failed: {str(e)}",
            "available": False,
            "configured": False,
            "timestamp": datetime.now().isoformat()
        }

@app.post("/api/tests/generate-with-llm")
async def generate_tests_with_llm(request: Dict[str, Any] = Body(...)):
    """
    🚀 LLM-POWERED TEST GENERATION
    
    Generate test cases using Ollama LLM instead of templates
    Provides more intelligent, context-aware test generation
    
    Request body:
    - selected_files: List of file dictionaries
    - selected_categories: List of category names
    - additional_context: Optional user prompt
    - model: Ollama model to use (default: phi3)
    - max_tests_per_file: Maximum tests per file
    """
    if not OLLAMA_AVAILABLE:
        raise HTTPException(status_code=503, detail="Ollama services not available")
    
    try:
        from services.ollama_client import get_ollama_client
        from services.prompt_builder import PromptBuilder
        
        # Extract parameters
        selected_files = request.get('selected_files', request.get('selected_file_details', []))
        selected_categories = request.get('selected_categories', request.get('test_type_ids', []))
        additional_context = request.get('additional_context', request.get('description', ''))
        model = request.get('model', 'phi3')
        max_tests = request.get('max_tests_per_file', 5)
        
        print(f"\n{'='*90}")
        print(f"🚀 LLM-POWERED TEST GENERATION")
        print(f"{'='*90}")
        print(f"[LLM] Model: {model}")
        print(f"[LLM] Files: {len(selected_files)}")
        print(f"[LLM] Categories: {selected_categories}")
        
        # Initialize services
        client = get_ollama_client(model)
        prompt_builder = PromptBuilder()
        
        all_generated_tests = []
        
        # Generate tests for each file
        for file_info in selected_files:
            file_name = file_info.get('name', 'Unknown')
            file_content = file_info.get('content', '')
            
            # If content not provided, use placeholder
            if not file_content:
                file_content = f"This is a placeholder for {file_name}. In production, fetch actual content."
            
            for category in selected_categories:
                print(f"[LLM] Generating tests for {file_name} - {category}")
                
                # Build prompt
                prompt = prompt_builder.build_test_generation_prompt(
                    file_content=file_content,
                    category=category,
                    file_name=file_name,
                    additional_context=additional_context,
                    test_types=["Positive", "Negative"]
                )
                
                # Generate with LLM
                try:
                    result = client.generate_structured(prompt, temperature=0.7)
                    
                    if "test_cases" in result:
                        tests = result["test_cases"]
                        
                        # Add metadata
                        for test in tests:
                            test['source_file'] = file_name
                            test['category'] = category
                            test['generation_method'] = 'ollama_llm'
                            test['model_used'] = model
                            test['generated_at'] = datetime.now().isoformat()
                        
                        all_generated_tests.extend(tests)
                        print(f"[LLM] ✅ Generated {len(tests)} tests")
                    else:
                        print(f"[LLM] ⚠️ No test_cases in response: {result.get('error', 'Unknown')}")
                
                except Exception as e:
                    print(f"[LLM] ❌ Generation failed: {str(e)}")
        
        print(f"[LLM] Total generated: {len(all_generated_tests)} tests")
        print(f"{'='*90}\n")
        
        return {
            'success': True,
            'generated': len(all_generated_tests),
            'test_cases': all_generated_tests,
            'summary': {
                'total': len(all_generated_tests),
                'model_used': model,
                'files_processed': len(selected_files),
                'categories_processed': len(selected_categories)
            },
            'message': f'✅ Generated {len(all_generated_tests)} tests using {model}',
            'timestamp': datetime.now().isoformat(),
            'generation_method': 'ollama_llm_powered'
        }
    
    except Exception as e:
        print(f"[LLM] [ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"LLM generation failed: {str(e)}")

@app.post("/api/tests/execute")
async def execute_tests(request: Dict[str, Any] = Body(...)):
    """
    🎯 EXECUTE TEST CASES
    
    Execute generated test cases using Ollama LLM
    Simulates RAG system queries and collects responses
    
    Request body:
    - test_cases: List of test case dictionaries
    - model: Ollama model to use (default: phi3)
    - parallel: Enable parallel execution (default: False, not recommended for CPU)
    - max_workers: Maximum parallel workers (default: 2 for CPU-only systems)
    """
    if not OLLAMA_AVAILABLE:
        raise HTTPException(status_code=503, detail="Ollama services not available")
    
    try:
        from execution.test_executor import get_test_executor
        
        # Extract parameters
        test_cases = request.get('test_cases', [])
        model = request.get('model', 'phi3')  # CPU-optimized default
        parallel = request.get('parallel', False)
        max_workers = request.get('max_workers', 2)  # CPU-friendly: 2 workers max
        
        if not test_cases:
            return {
                'success': False,
                'error': 'No test cases provided',
                'results': []
            }
        
        print(f"\n{'='*90}")
        print(f"🎯 TEST EXECUTION")
        print(f"{'='*90}")
        print(f"[EXECUTE] Model: {model}")
        print(f"[EXECUTE] Test cases: {len(test_cases)}")
        print(f"[EXECUTE] Parallel: {parallel}")
        
        # Initialize executor
        executor = get_test_executor(model)
        
        # Execute tests
        if parallel:
            results = executor.execute_batch(test_cases, parallel=True, max_workers=max_workers)
        else:
            results = executor.execute_batch(test_cases, parallel=False)
        
        # Get summary
        summary = executor.get_execution_summary()
        
        print(f"[EXECUTE] ✅ Completed: {summary['total_executed']} tests")
        print(f"[EXECUTE] Success rate: {summary['success_rate']}")
        print(f"[EXECUTE] Avg time: {summary['average_execution_time_seconds']}s")
        print(f"{'='*90}\n")
        
        return {
            'success': True,
            'results': results,
            'summary': summary,
            'message': f"Executed {len(results)} tests",
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        print(f"[EXECUTE] [ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Test execution failed: {str(e)}")

@app.post("/api/tests/evaluate")
async def evaluate_test_results(request: Dict[str, Any] = Body(...)):
    """
    📊 EVALUATE TEST RESULTS
    
    Evaluate test execution results using multiple metrics:
    - LLM-based evaluation
    - Semantic similarity
    - Keyword matching
    
    Request body:
    - execution_results: List of execution result dictionaries
    - use_llm: Use LLM for evaluation (default: True)
    - model: Model to use for evaluation (default: phi3)
    """
    if not OLLAMA_AVAILABLE:
        raise HTTPException(status_code=503, detail="Ollama services not available")
    
    try:
        from evaluation.evaluator import get_evaluator
        
        # Extract parameters
        execution_results = request.get('execution_results', [])
        use_llm = request.get('use_llm', True)
        model = request.get('model', 'phi3')
        
        if not execution_results:
            return {
                'success': False,
                'error': 'No execution results provided',
                'evaluation': {}
            }
        
        print(f"\n{'='*90}")
        print(f"📊 TEST EVALUATION")
        print(f"{'='*90}")
        print(f"[EVALUATE] Results: {len(execution_results)}")
        print(f"[EVALUATE] Use LLM: {use_llm}")
        print(f"[EVALUATE] Model: {model}")
        
        # Initialize evaluator
        evaluator = get_evaluator(use_llm=use_llm, model=model)
        
        # Evaluate
        evaluation = evaluator.evaluate_batch(execution_results)
        
        # Generate report
        report = evaluator.generate_report(evaluation)
        
        print(f"[EVALUATE] ✅ Complete")
        print(f"[EVALUATE] Pass rate: {evaluation['pass_rate']}")
        print(f"[EVALUATE] Avg score: {evaluation['average_score']}/100")
        print(f"{'='*90}\n")
        
        return {
            'success': True,
            'evaluation': evaluation,
            'report': report,
            'message': f"Evaluated {evaluation['total_tests']} tests",
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        print(f"[EVALUATE] [ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

@app.post("/api/tests/execute-and-evaluate")
async def execute_and_evaluate(request: Dict[str, Any] = Body(...)):
    """
    🔄 EXECUTE AND EVALUATE (Complete Flow)
    
    Run the complete test flow:
    1. Execute test cases
    2. Evaluate results
    3. Return comprehensive report
    
    Request body:
    - test_cases: List of test cases
    - model: Model for execution and evaluation
    - parallel: Enable parallel execution
    """
    if not OLLAMA_AVAILABLE:
        raise HTTPException(status_code=503, detail="Ollama services not available")
    
    try:
        # Step 1: Execute tests
        execution_request = {
            'test_cases': request.get('test_cases', []),
            'model': request.get('model', 'phi3'),  # CPU-optimized default
            'parallel': request.get('parallel', False),
            'max_workers': request.get('max_workers', 2)  # CPU-friendly: 2 workers max
        }
        
        execution_response = await execute_tests(execution_request)
        
        if not execution_response['success']:
            return execution_response
        
        # Step 2: Evaluate results
        evaluation_request = {
            'execution_results': execution_response['results'],
            'use_llm': request.get('use_llm', True),
            'model': request.get('model', 'llama3')
        }
        
        evaluation_response = await evaluate_test_results(evaluation_request)
        
        # Combine results
        return {
            'success': True,
            'execution': execution_response,
            'evaluation': evaluation_response,
            'complete_flow': True,
            'message': '✅ Complete test flow executed successfully',
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Complete flow failed: {str(e)}")

# ============================================
# ENHANCED EXECUTION & REPORTING ENDPOINTS
# ============================================

# Store execution history (in production, use database)
execution_history = []

@app.post("/execute")
async def execute_validation(request: Dict[str, Any] = Body(...)):
    """
    🎯 EXECUTE VALIDATION (Complete Flow)
    
    Execute test validation with PASS/FAIL logic, scoring, and comprehensive results
    
    Request body:
    - test_cases: List of test cases to execute
    - options: Execution options (model, parallel, etc.)
    
    Returns:
    - Execution results
    - Validation results with PASS/FAIL
    - Summary statistics
    - Category breakdown
    """
    if not OLLAMA_AVAILABLE:
        return {
            'success': False,
            'error': 'Ollama services not available',
            'results': []
        }
    
    try:
        from execution.test_executor import get_test_executor
        from evaluation.evaluator import Evaluator
        
        test_cases = request.get('test_cases', [])
        options = request.get('options', {})
        
        if not test_cases:
            return {
                'success': False,
                'error': 'No test cases provided',
                'results': []
            }
        
        print(f"\n{'='*100}")
        print(f"🎯 EXECUTE VALIDATION - Complete Flow")
        print(f"{'='*100}")
        print(f"[VALIDATION] Test cases: {len(test_cases)}")
        print(f"[VALIDATION] Model: {options.get('model', 'phi3')}")
        
        # Step 1: Execute tests
        executor = get_test_executor(options.get('model', 'phi3'))
        execution_results = executor.execute_batch(
            test_cases,
            parallel=options.get('parallel', False),
            max_workers=options.get('max_workers', 2)
        )
        
        # Step 2: Evaluate results
        evaluator = Evaluator(use_llm=options.get('use_llm', True), model=options.get('model', 'phi3'))
        evaluation_results = []
        
        for exec_result in execution_results:
            eval_result = evaluator.evaluate(exec_result)
            evaluation_results.append(eval_result)
        
        # Step 3: Calculate summary statistics
        total_tests = len(execution_results)
        passed_tests = sum(1 for e in evaluation_results if e.get('pass', False))
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Category breakdown
        category_stats = {}
        for exec_result, eval_result in zip(execution_results, evaluation_results):
            category = exec_result.get('metadata', {}).get('category', 'Unknown')
            if category not in category_stats:
                category_stats[category] = {'total': 0, 'passed': 0, 'failed': 0}
            
            category_stats[category]['total'] += 1
            if eval_result.get('pass', False):
                category_stats[category]['passed'] += 1
            else:
                category_stats[category]['failed'] += 1
        
        # Combine execution and evaluation results
        combined_results = []
        for exec_res, eval_res in zip(execution_results, evaluation_results):
            combined = {
                **exec_res,
                'validation': eval_res,
                'pass': eval_res.get('pass', False),
                'score': eval_res.get('score', 0),
                'issues': eval_res.get('issues', [])
            }
            combined_results.append(combined)
        
        # Store in history
        execution_record = {
            'id': f"exec_{len(execution_history) + 1}",
            'timestamp': datetime.now().isoformat(),
            'total_tests': total_tests,
            'passed': passed_tests,
            'failed': failed_tests,
            'pass_rate': pass_rate,
            'results': combined_results,
            'summary': {
                'total': total_tests,
                'passed': passed_tests,
                'failed': failed_tests,
                'pass_rate': round(pass_rate, 2),
                'category_breakdown': category_stats
            }
        }
        execution_history.append(execution_record)
        
        print(f"[VALIDATION] ✅ Completed: {total_tests} tests")
        print(f"[VALIDATION] Pass Rate: {pass_rate:.1f}%")
        print(f"[VALIDATION] Passed: {passed_tests}, Failed: {failed_tests}")
        print(f"{'='*100}\n")
        
        return {
            'success': True,
            'results': combined_results,
            'summary': {
                'total_tests': total_tests,
                'passed': passed_tests,
                'failed': failed_tests,
                'pass_rate': round(pass_rate, 2),
                'avg_execution_time': round(
                    sum(e.get('execution_time_seconds', 0) for e in execution_results) / total_tests if total_tests > 0 else 0,
                    2
                ),
                'avg_score': round(
                    sum(e.get('score', 0) for e in evaluation_results) / total_tests if total_tests > 0 else 0,
                    2
                ),
                'category_breakdown': category_stats
            },
            'execution_id': execution_record['id'],
            'timestamp': execution_record['timestamp'],
            'message': f"✅ Executed {total_tests} tests - {passed_tests} passed, {failed_tests} failed"
        }
    
    except Exception as e:
        print(f"[VALIDATION] [ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e),
            'results': []
        }

@app.get("/api/execute/report")
async def download_execution_report(execution_id: str = Query(...)):
    """
    📊 DOWNLOAD EXCEL REPORT
    
    Download comprehensive Excel report for execution results
    
    Query params:
    - execution_id: ID of the execution to generate report for
    
    Returns:
    - Excel file download
    """
    try:
        from report_generator import get_report_generator
        from fastapi.responses import Response
        
        # Find execution in history
        execution = next((e for e in execution_history if e['id'] == execution_id), None)
        
        if not execution:
            raise HTTPException(status_code=404, detail=f"Execution {execution_id} not found")
        
        # Extract execution and evaluation results
        execution_results = []
        evaluation_results = []
        
        for result in execution['results']:
            exec_res = {k: v for k, v in result.items() if k != 'validation'}
            eval_res = result.get('validation', {})
            execution_results.append(exec_res)
            evaluation_results.append(eval_res)
        
        # Generate Excel report
        report_gen = get_report_generator()
        excel_bytes = report_gen.generate_excel_report(
            execution_results,
            evaluation_results,
            metadata={
                'title': 'RAG Test Execution Report',
                'timestamp': execution['timestamp'],
                'total_tests': execution['total_tests'],
                'pass_rate': execution['pass_rate']
            }
        )
        
        # Return as downloadable file
        filename = f"RAG_Test_Report_{execution_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return Response(
            content=excel_bytes,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

@app.get("/api/execute/history")
async def get_execution_history(limit: int = Query(10, ge=1, le=100)):
    """
    📜 GET EXECUTION HISTORY
    
    Retrieve past execution results
    
    Query params:
    - limit: Maximum number of executions to return (default: 10, max: 100)
    
    Returns:
    - List of execution summaries
    """
    try:
        # Get latest executions (most recent first)
        recent_executions = execution_history[-limit:][::-1]
        
        # Return summary (exclude detailed results)
        summaries = [
            {
                'id': exec['id'],
                'timestamp': exec['timestamp'],
                'total_tests': exec['total_tests'],
                'passed': exec['passed'],
                'failed': exec['failed'],
                'pass_rate': exec['pass_rate'],
                'summary': exec['summary']
            }
            for exec in recent_executions
        ]
        
        return {
            'success': True,
            'history': summaries,
            'total_executions': len(execution_history)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")

# ============================================
# VERIFICATION ASSISTANT CHATBOT
# ============================================

class VerificationChatRequest(BaseModel):
    """Request model for verification chatbot"""
    message: str
    execution_results: Optional[List[Dict[str, Any]]] = []
    conversation_history: Optional[List[Dict[str, str]]] = []
    data_source: Optional[Dict[str, Any]] = None  # Selected knowledge source configuration

async def query_knowledge_source(user_query: str, data_source_config: Dict[str, Any]) -> str:
    """
    Query the selected knowledge source for relevant context
    
    Args:
        user_query: The user's question
        data_source_config: Configuration including source_type, source_status, and config
    
    Returns:
        Relevant context from the knowledge source
    """
    if not data_source_config or data_source_config.get('source_status') != 'connected':
        return ""
    
    source_type = data_source_config.get('source_type', '')
    config = data_source_config.get('config', {})
    context_parts = []
    
    try:
        # SharePoint Knowledge Source
        if source_type == 'sharepoint':
            site_url = config.get('site_url', '')
            library_path = config.get('library_path', '')
            selected_files = config.get('selected_files', [])
            
            if site_url and library_path:
                context_parts.append(f"📂 **SharePoint Source:** {site_url}/{library_path}")
                if selected_files:
                    context_parts.append(f"   Selected Files: {len(selected_files)} file(s)")
                    # Limit to first 5 files for context
                    for file_id in selected_files[:5]:
                        context_parts.append(f"   - {file_id}")
        
        # Jira Knowledge Source
        elif source_type == 'jira':
            connection_type = config.get('connection_type', '')
            
            if connection_type == 'azure':
                search_url = config.get('search_url', '')
                index_name = config.get('index_name', '')
                if search_url and index_name:
                    context_parts.append(f"🔍 **Jira Source (via Azure Search):** {index_name}")
                    
                    # Try to query Azure Search for relevant Jira issues
                    try:
                        from azure_search_connector import AzureSearchConnector
                        connector = AzureSearchConnector()
                        # Simple search - get top 3 relevant issues
                        results = connector.search(user_query, top=3)
                        if results:
                            context_parts.append(f"   Found {len(results)} relevant issues:")
                            for result in results:
                                issue_key = result.get('issue_key', 'N/A')
                                summary = result.get('summary', 'N/A')
                                context_parts.append(f"   - [{issue_key}] {summary}")
                    except Exception as e:
                        context_parts.append(f"   (Could not retrieve issues: {str(e)})")
            
            elif connection_type == 'direct':
                jira_url = config.get('jira_url', '')
                if jira_url:
                    context_parts.append(f"🔍 **Jira Source (Direct API):** {jira_url}")
                    context_parts.append(f"   Query: {user_query}")
        
        # GitHub Knowledge Source
        elif source_type == 'github':
            repo = config.get('repo', '')
            branch = config.get('branch', 'main')
            path = config.get('path', '')
            
            if repo:
                context_parts.append(f"📦 **GitHub Source:** {repo}")
                context_parts.append(f"   Branch: {branch}")
                if path:
                    context_parts.append(f"   Path: {path}")
        
        # Azure DevOps Knowledge Source
        elif source_type == 'azure':
            organization = config.get('organization', '')
            project = config.get('project', '')
            
            if organization and project:
                context_parts.append(f"🔷 **Azure DevOps Source:** {organization}/{project}")
        
        if context_parts:
            return "\n".join(context_parts)
        else:
            return ""
    
    except Exception as e:
        print(f"[ERROR] Failed to query knowledge source: {str(e)}")
        return f"⚠️ Error accessing {source_type} knowledge source"


@app.post("/api/generate-variance")
async def generate_variance(request: Dict[str, Any] = Body(...)):
    """
    🔀 ENHANCED QUERY VARIANCE GENERATOR
    
    Generates semantic variations of test queries for RAG robustness testing
    Now supports document-aware variance generation using OpenAI
    
    Request body:
    - test_data: Original test query/data
    - category: Test category
    - count: Number of variations to generate (default: 5)
    - document_context: (Optional) Relevant document content for context-aware variances
    - source_name: (Optional) Name of the source document
    
    Returns:
    - variants: List of semantic query variations
    - method: Generation method used (openai_context_aware, ai_generated, smart_template)
    """
    try:
        print(f"[VARIANCE] Received request: {request}")
        test_data = request.get('test_data', '')
        category = request.get('category', '')
        count = request.get('count', 5)
        document_context = request.get('document_context', '')
        source_name = request.get('source_name', '')
        
        print(f"[VARIANCE] Extracted - test_data: '{test_data}', category: '{category}', count: {count}")
        if document_context:
            print(f"[VARIANCE] Document context provided: {len(document_context)} chars from '{source_name}'")
        
        if not test_data or not test_data.strip():
            raise HTTPException(status_code=400, detail="test_data is required")
        
        # 🎯 PRIORITY 1: Try Enhanced OpenAI-based generation with document context
        if ENHANCED_ANALYZER_AVAILABLE and document_context:
            try:
                print(f"[VARIANCE] Using Enhanced OpenAI analyzer with document context")
                analyzer = get_document_analyzer()
                
                variants = analyzer.generate_context_aware_variances(
                    original_query=test_data,
                    document_context=document_context,
                    category=category,
                    count=count
                )
                
                if variants and len(variants) >= count:
                    print(f"[VARIANCE] ✅ Generated {len(variants)} context-aware variances using OpenAI")
                    return {
                        'success': True,
                        'variants': variants[:count],
                        'count': len(variants[:count]),
                        'method': 'openai_context_aware',
                        'source': source_name
                    }
                    
            except Exception as e:
                print(f"[VARIANCE] OpenAI context-aware generation failed: {str(e)}")
                # Fall through to next method
        
        # 🎯 PRIORITY 2: Use Ollama to generate semantic variations if available
        if OLLAMA_AVAILABLE:
            try:
                from services.ollama_client import get_ollama_client
                
                ollama = get_ollama_client()
                
                # Optimized prompt for better semantic similarity
                prompt = f"""You are a query rewriter for a software testing knowledge base. Create {count} semantically similar variations of this query while preserving the core meaning and intent.

Original Query: "{test_data}"
Category: {category}

RULES:
1. Keep the SAME topic and intent as the original
2. Use synonyms and rephrase naturally
3. Maintain similar question structure if it's a question
4. Variations should retrieve the SAME information from a search system
5. Include different phrasings: formal, casual, technical, concise
6. PRESERVE the core keywords related to: {category}

BAD Example (changes topic):
Original: "Why do we need Software Testing?"
Bad: "What is automated testing?" ❌ (different topic)

GOOD Example (same topic, different phrasing):
Original: "Why do we need Software Testing?"
Good Variations:
- "What is the purpose of software testing?"
- "Explain the necessity of testing software"
- "Why is testing important in software development?"
- "What are the benefits of software testing?"
- "Reasons for performing software testing"

Now generate {count} variations for: "{test_data}"

Return ONLY a JSON array (no explanation):
["variation 1", "variation 2", "variation 3", ...]
"""
                
                # Use reduced timeout for faster response (30 seconds instead of 600)
                response = ollama.generate(prompt=prompt, timeout=30, temperature=0.7, max_tokens=300)
                
                # response is a string (the generated text)
                response_text = response
                
                # Try to parse JSON
                import json
                import re
                
                # Find JSON array in response
                json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
                if json_match:
                    variants = json.loads(json_match.group(0))
                    # Filter out any empty or invalid variants
                    variants = [v.strip() for v in variants if v and v.strip() and len(v.strip()) > 5]
                else:
                    # Fallback to template variations
                    variants = generate_smart_variations(test_data, category, count)
                
                return {
                    'success': True,
                    'variants': variants[:count],
                    'count': len(variants[:count]),
                    'method': 'ai_generated'
                }
                
            except requests.exceptions.Timeout:
                print(f"[VARIANCE] AI generation timed out, using smart template")
                variants = generate_smart_variations(test_data, category, count)
                return {
                    'success': True,
                    'variants': variants,
                    'count': len(variants),
                    'method': 'smart_template_timeout'
                }
            except Exception as e:
                print(f"[VARIANCE] AI generation failed: {str(e)}")
                # Fallback to improved template-based
                variants = generate_smart_variations(test_data, category, count)
                return {
                    'success': True,
                    'variants': variants,
                    'count': len(variants),
                    'method': 'smart_template_fallback'
                }
        else:
            # Improved template-based variations when Ollama not available
            variants = generate_smart_variations(test_data, category, count)
            return {
                'success': True,
                'variants': variants,
                'count': len(variants),
                'method': 'smart_template'
            }
            
    except Exception as e:
        print(f"[ERROR] Variance generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Variance generation error: {str(e)}")


def generate_smart_variations(test_data: str, category: str, count: int = 5) -> List[str]:
    """
    Generate intelligent template-based query variations that preserve semantic meaning
    
    Args:
        test_data: Original query
        category: Test category for context
        count: Number of variations to generate
    
    Returns:
        List of semantically similar query variations
    """
    variations = []
    test_lower = test_data.lower().strip()
    
    # Detect question type
    is_why = test_lower.startswith('why')
    is_what = test_lower.startswith('what')
    is_how = test_lower.startswith('how')
    is_when = test_lower.startswith('when')
    is_where = test_lower.startswith('where')
    is_question = is_why or is_what or is_how or is_when or is_where
    
    # Extract core topic (remove question words)
    core_topic = test_data
    for qword in ['why do we need', 'what is', 'how does', 'when should', 'where can', 
                   'why', 'what', 'how', 'when', 'where', 'explain', 'describe']:
        if test_lower.startswith(qword):
            core_topic = test_data[len(qword):].strip()
            break
    
    # Remove trailing punctuation
    core_topic = core_topic.rstrip('?!.')
    
    # Generate context-aware variations
    if is_why:
        # "Why" questions - focus on purpose, reason, importance
        variations.extend([
            f"What is the purpose of {core_topic}?",
            f"Explain the importance of {core_topic}",
            f"Why is {core_topic} necessary?",
            f"What are the benefits of {core_topic}?",
            f"Reasons for {core_topic}",
            f"Why should we use {core_topic}?",
            f"What makes {core_topic} important?"
        ])
    
    elif is_what:
        # "What" questions - focus on definition, explanation
        variations.extend([
            f"Define {core_topic}",
            f"Explain {core_topic}",
            f"Describe {core_topic}",
            f"Tell me about {core_topic}",
            f"What does {core_topic} mean?",
            f"{core_topic} explanation",
            f"Overview of {core_topic}"
        ])
    
    elif is_how:
        # "How" questions - focus on process, method
        variations.extend([
            f"Explain how {core_topic}",
            f"What is the process for {core_topic}?",
            f"Steps for {core_topic}",
            f"Describe the method of {core_topic}",
            f"{core_topic} process",
            f"How to perform {core_topic}",
            f"{core_topic} workflow"
        ])
    
    else:
        # Generic statement or other question types
        variations.extend([
            f"What is {core_topic}?",
            f"Explain {core_topic}",
            f"Tell me about {core_topic}",
            f"Describe {core_topic}",
            f"{core_topic} overview",
            f"Define {core_topic}",
            f"Information about {core_topic}"
        ])
    
    # Add category-specific variations if category provided
    if category and category.lower() not in ['general', 'uncategorized', '']:
        variations.append(f"{core_topic} in {category}")
        variations.append(f"{category}: {core_topic}")
    
    # Add synonym-based variations for common testing terms
    synonyms_map = {
        'testing': ['validation', 'verification', 'quality assurance', 'QA', 'checking'],
        'software': ['application', 'system', 'program', 'code'],
        'test case': ['test scenario', 'test script', 'test specification'],
        'bug': ['defect', 'issue', 'error', 'fault'],
        'requirement': ['specification', 'criteria', 'needs'],
        'regression': ['re-testing', 'regression validation'],
        'performance': ['speed', 'efficiency', 'responsiveness'],
        'security': ['safety', 'protection', 'vulnerability testing']
    }
    
    # Apply synonyms to core_topic
    for original, synonyms in synonyms_map.items():
        if original in core_topic.lower():
            for syn in synonyms[:2]:  # Limit to 2 synonyms
                varied = core_topic.lower().replace(original, syn)
                if is_question:
                    variations.append(f"What is {varied}?")
                else:
                    variations.append(varied.capitalize())
    
    # Remove duplicates while preserving order
    seen = set()
    unique_variations = []
    for v in variations:
        v_clean = v.strip()
        if v_clean and v_clean.lower() not in seen and v_clean.lower() != test_lower:
            seen.add(v_clean.lower())
            unique_variations.append(v_clean)
    
    # Return requested count
    return unique_variations[:count]


def generate_template_variations(test_data: str, count: int = 5) -> List[str]:
    """Legacy template-based query variations (kept for backward compatibility)"""
    variations = []
    
    # Paraphrased
    variations.append(f"Explain {test_data.lower()}")
    
    # Question form
    if not test_data.lower().startswith(('what', 'how', 'why', 'when', 'where', 'who')):
        variations.append(f"What is {test_data.lower()}?")
    
    # Tell me form
    variations.append(f"Tell me about {test_data.lower()}")
    
    # Short form
    words = test_data.split()
    if len(words) > 2:
        variations.append(" ".join(words[-2:]).lower())
    
    # How form
    variations.append(f"How does {test_data.lower()} work?")
    
    # Purpose form
    variations.append(f"Purpose of {test_data.lower()}")
    
    # Describe form
    variations.append(f"Describe {test_data.lower()}")
    
    # Return requested count
    return variations[:count]


@app.post("/api/analyze-document")
async def analyze_document(request: Dict[str, Any] = Body(...)):
    """
    🔍 ENHANCED DOCUMENT ANALYSIS ENDPOINT
    
    Deep document analysis using OpenAI to identify testable content
    
    Request:
    {
        "file_name": "Employee_Handbook.pdf",
        "pages_data": [{"page_number": 1, "content": "..."}, ...],
        "analysis_depth": "quick|medium|deep"
    }
    
    Response:
    {
        "success": true,
        "analysis": {
            "main_topics": ["topic1", "topic2", ...],
            "sections": [...],
            "test_opportunities": [...],
            "recommended_test_count": 10
        }
    }
    """
    try:
        if not ENHANCED_ANALYZER_AVAILABLE:
            raise HTTPException(
                status_code=503,
                detail="Enhanced document analyzer not available. Please ensure OpenAI is configured."
            )
        
        file_name = request.get('file_name')
        pages_data = request.get('pages_data', [])
        analysis_depth = request.get('analysis_depth', 'medium')
        
        if not file_name or not pages_data:
            raise HTTPException(
                status_code=400,
                detail="file_name and pages_data are required"
            )
        
        print(f"[ANALYZE-DOC] Analyzing {file_name} with depth: {analysis_depth}")
        
        analyzer = get_document_analyzer()
        
        result = analyzer.analyze_document_structure(
            file_name=file_name,
            pages_data=pages_data,
            analysis_depth=analysis_depth
        )
        
        print(f"[ANALYZE-DOC] ✅ Analysis complete: {result.get('method', 'unknown')}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Document analysis failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Document analysis error: {str(e)}"
        )


@app.post("/api/improve-test-data")
async def improve_test_data(request: Dict[str, Any] = Body(...)):
    """
    💡 TEST DATA IMPROVEMENT ENDPOINT
    
    Suggest improvements to test data using OpenAI based on document context
    
    Request:
    {
        "original_test_data": "What is leave?",
        "document_context": "Annual leave policy: Employees receive 20 days...",
        "category": "Retrieval Accuracy"
    }
    
    Response:
    {
        "success": true,
        "original": "What is leave?",
        "improvements": [
            {
                "improved_query": "What is the annual leave policy for full-time employees?",
                "rationale": "More specific, references document content",
                "expected_content": "20 days annual leave information",
                "pages": "14-15"
            }
        ]
    }
    """
    try:
        if not ENHANCED_ANALYZER_AVAILABLE:
            raise HTTPException(
                status_code=503,
                detail="Enhanced document analyzer not available. Please ensure OpenAI is configured."
            )
        
        original_test_data = request.get('original_test_data')
        document_context = request.get('document_context', '')
        category = request.get('category', 'General')
        
        if not original_test_data:
            raise HTTPException(
                status_code=400,
                detail="original_test_data is required"
            )
        
        print(f"[IMPROVE-TEST] Improving: '{original_test_data}' (Category: {category})")
        
        analyzer = get_document_analyzer()
        
        result = analyzer.suggest_test_data_improvements(
            original_test_data=original_test_data,
            document_context=document_context,
            category=category
        )
        
        if result.get('success'):
            print(f"[IMPROVE-TEST] ✅ Generated {len(result.get('improvements', []))} improvement suggestions")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Test data improvement failed: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Test data improvement error: {str(e)}"
        )


@app.post("/api/verification-chat")
async def verification_chat(request: VerificationChatRequest):
    """
    🤖 VERIFICATION ASSISTANT CHATBOT
    
    AI-powered assistant for test result analysis and debugging
    
    Request body:
    - message: User's question or request
    - execution_results: Current test execution results (optional)
    - conversation_history: Previous chat messages (optional)
    
    Returns:
    - AI response with analysis, suggestions, and insights
    """
    if not OLLAMA_AVAILABLE:
        return {
            'success': False,
            'error': 'Ollama services not available',
            'response': 'Verification assistant is currently unavailable. Please ensure Ollama is running.'
        }
    
    try:
        from services.ollama_client import get_ollama_client
        
        # Get execution context
        results_summary = ""
        if request.execution_results:
            total = len(request.execution_results)
            passed = sum(1 for r in request.execution_results if r.get('pass', False))
            failed = total - passed
            
            results_summary = f"""
📊 **Current Execution Context:**
- Total Tests: {total}
- Passed: {passed} ({round(passed/total*100, 1)}%)
- Failed: {failed} ({round(failed/total*100, 1)}%)

**Recent Test Results:**
"""
            # Add top 5 failed tests for context
            failed_tests = [r for r in request.execution_results if not r.get('pass', False)][:5]
            for test in failed_tests:
                results_summary += f"\n- {test.get('testId', 'Unknown')}: {test.get('testCase', 'N/A')}"
                if test.get('issues'):
                    results_summary += f"\n  Issues: {', '.join(test['issues'])}"
        
        # Build conversation context
        conversation_context = ""
        if request.conversation_history:
            for msg in request.conversation_history[-5:]:  # Last 5 messages
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                conversation_context += f"\n{role.upper()}: {content}\n"
        
        # Get knowledge source context
        knowledge_context = ""
        if request.data_source:
            source_type = request.data_source.get('source_type', 'none')
            knowledge_context = await query_knowledge_source(request.message, request.data_source)
            
            if knowledge_context:
                knowledge_context = f"""
📚 **Knowledge Source Context ({source_type.upper()}):**
{knowledge_context}
"""
            else:
                # Indicate source is available but no specific context found
                if source_type != 'none':
                    knowledge_context = f"\n📚 **Knowledge Source:** {source_type.upper()} (connected)\n"
        
        # Build verification assistant prompt
        system_prompt = """You are a Verification Assistant for a RAG (Retrieval-Augmented Generation) testing system.

Your role is to:
1. Analyze test execution results and identify patterns
2. Explain why tests fail and suggest specific fixes
3. Answer questions about test coverage and quality
4. Provide debugging guidance for failed tests
5. Recommend best practices for test improvement
6. When a knowledge source is connected, use it to provide context-aware answers about the data

Be concise, technical, and actionable. Focus on practical solutions."""
        
        user_prompt = f"""{system_prompt}

{results_summary}

{knowledge_context}

{conversation_context}

**User Question:**
{request.message}

**Your Response (be concise):**"""
        
        # Generate response using Ollama with increased timeout for CPU systems
        llm = get_ollama_client("phi3")
        response = llm.generate(user_prompt, temperature=0.7, timeout=120)
        
        return {
            'success': True,
            'response': response,
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        print(f"[CHATBOT ERROR] {str(e)}")
        return {
            'success': False,
            'error': str(e),
            'response': 'I encountered an error processing your request. Please try again.'
        }

# ============================================
# AZURE SEARCH INTEGRATION
# ============================================

# Import Azure Search Connector
try:
    from azure_search_connector import AzureSearchConnector, JiraSearchConnector
    AZURE_SEARCH_AVAILABLE = True
except ImportError:
    AZURE_SEARCH_AVAILABLE = False
    print("[WARNING] Azure Search connector not available. Install 'requests' package.")

# Store active connections (in production, use proper database)
active_connections = {}

class AzureSearchConfig(BaseModel):
    """Configuration model for Azure Search"""
    search_url: str
    api_key: str
    index_name: str
    connection_name: str = "default"

@app.post("/api/azure-search/configure")
async def configure_azure_search(config: AzureSearchConfig):
    """
    Configure Azure Cognitive Search connection
    
    Body:
        {
            "search_url": "https://your-service.search.windows.net",
            "api_key": "your-api-key",
            "index_name": "your-index-name",
            "connection_name": "jira" (optional)
        }
    """
    try:
        if not AZURE_SEARCH_AVAILABLE:
            raise HTTPException(
                status_code=503, 
                detail="Azure Search connector not available. Install required dependencies."
            )
        
        # Create connector instance
        if "jira" in config.index_name.lower() or config.connection_name.lower() == "jira":
            connector = JiraSearchConnector(
                search_url=config.search_url,
                api_key=config.api_key,
                index_name=config.index_name
            )
            # Mark as configured in source_configurations
            if config.connection_name == "jira":
                source_configurations["jira"] = {
                    'config': {
                        'search_url': config.search_url,
                        'index_name': config.index_name,
                        'api_key': config.api_key,  # Store for persistence
                        'connection_type': 'azure_search'
                    },
                    'configured_at': datetime.now().isoformat(),
                    'status': 'connected'
                }
            
            # Save configurations
            save_configurations()
        else:
            connector = AzureSearchConnector(
                search_url=config.search_url,
                api_key=config.api_key,
                index_name=config.index_name
            )
        
        # Test connection
        test_result = connector.test_connection()
        
        if test_result["status"] == "success":
            # Store connection
            active_connections[config.connection_name] = connector
            
            return {
                "status": "success",
                "message": "Azure Search configured successfully",
                "connection_name": config.connection_name,
                "connection_test": test_result,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to connect to Azure Search",
                "details": test_result,
                "timestamp": datetime.now().isoformat()
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Configuration error: {str(e)}")

@app.post("/api/azure-search/test-connection")
async def test_azure_search_connection(config: AzureSearchConfig):
    """
    Test connection to Azure Cognitive Search and automatically configure on success
    """
    try:
        if not AZURE_SEARCH_AVAILABLE:
            raise HTTPException(
                status_code=503,
                detail="Azure Search connector not available"
            )
        
        # Create temporary connector
        connector = AzureSearchConnector(
            search_url=config.search_url,
            api_key=config.api_key,
            index_name=config.index_name
        )
        
        # Test connection
        test_result = connector.test_connection()
        
        # Get index stats if connection successful
        if test_result["status"] == "success":
            stats = connector.get_index_stats()
            test_result["stats"] = stats
            
            # 🔥 AUTO-CONFIGURE: Save connection on successful test
            print(f"[Azure Search] ✅ Test successful - Auto-configuring connection...")
            
            # Store the connector
            active_connections[config.connection_name] = connector
            
            # Update source configurations if this is for a specific source
            if "jira" in config.index_name.lower() or config.connection_name.lower() == "jira":
                source_configurations["jira"] = {
                    'config': {
                        'search_url': config.search_url,
                        'index_name': config.index_name,
                        'connection_type': 'azure_search'
                    },
                    'configured_at': datetime.now().isoformat(),
                    'status': 'connected'
                }
            
            # Save configurations
            save_configurations()
            
            test_result["auto_configured"] = True
            test_result["message"] = "✅ Azure Search connection tested and configured successfully"
            print(f"[Azure Search] ✅ Auto-configuration complete")
            
            # 🔥 FETCH FILES IMMEDIATELY: If this is a Jira index, fetch data
            if "jira" in config.index_name.lower() or config.connection_name.lower() == "jira":
                print(f"[Azure Search] 📂 Fetching Jira issues from index...")
                try:
                    files_response = await get_source_files("jira")
                    if files_response and 'data' in files_response:
                        test_result["files"] = files_response.get('data', [])
                        test_result["total_files"] = files_response.get('total', 0)
                        print(f"[Azure Search] ✅ Fetched {len(test_result['files'])} issues")
                    else:
                        test_result["files"] = []
                        test_result["total_files"] = 0
                        print(f"[Azure Search] ⚠️ No issues returned")
                except Exception as file_error:
                    print(f"[Azure Search] ⚠️ Could not fetch issues: {file_error}")
                    test_result["files"] = []
                    test_result["total_files"] = 0
                    test_result["files_fetch_error"] = str(file_error)
        
        return test_result
    
    except Exception as e:
        return {
            "status": "error",
            "message": f"Connection test failed: {str(e)}"
        }

@app.get("/api/azure-search/connections")
async def list_azure_search_connections():
    """List all configured Azure Search connections"""
    connections = []
    for name, connector in active_connections.items():
        connections.append({
            "name": name,
            "index_name": connector.index_name,
            "search_url": connector.search_url,
            "status": "active"
        })
    return {"connections": connections}

class SearchQuery(BaseModel):
    """Search query model"""
    query: str
    connection_name: str = "default"
    top: int = 10
    semantic: bool = False

@app.post("/api/azure-search/search")
async def search_azure_index(search_query: SearchQuery):
    """
    Search Azure Cognitive Search index
    
    Body:
        {
            "query": "test cases for data ingestion",
            "connection_name": "jira",
            "top": 10,
            "semantic": true
        }
    """
    try:
        if search_query.connection_name not in active_connections:
            raise HTTPException(
                status_code=404,
                detail=f"Connection '{search_query.connection_name}' not configured. Configure first using /api/azure-search/configure"
            )
        
        connector = active_connections[search_query.connection_name]
        
        # Perform search
        if search_query.semantic:
            results = connector.semantic_search(search_query.query, search_query.top)
        else:
            results = connector.search(search_query.query, search_query.top)
        
        return {
            "status": "success",
            "query": search_query.query,
            "results_count": len(results),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

class JiraSearchQuery(BaseModel):
    """Jira-specific search query"""
    query: str
    connection_name: str = "jira"
    project: Optional[str] = None
    issue_type: Optional[str] = None
    status: Optional[str] = None
    top: int = 10

@app.post("/api/azure-search/jira/search")
async def search_jira_issues(jira_query: JiraSearchQuery):
    """
    Search Jira issues with filters
    
    Body:
        {
            "query": "test automation",
            "project": "PROJ",
            "issue_type": "Test",
            "status": "Open",
            "top": 20
        }
    """
    try:
        if jira_query.connection_name not in active_connections:
            raise HTTPException(
                status_code=404,
                detail=f"Jira connection not configured"
            )
        
        connector = active_connections[jira_query.connection_name]
        
        if isinstance(connector, JiraSearchConnector):
            results = connector.search_jira_issues(
                query=jira_query.query,
                project=jira_query.project,
                issue_type=jira_query.issue_type,
                status=jira_query.status,
                top=jira_query.top
            )
        else:
            # Fallback to regular search
            results = connector.search(jira_query.query, jira_query.top)
        
        return {
            "status": "success",
            "query": jira_query.query,
            "filters": {
                "project": jira_query.project,
                "issue_type": jira_query.issue_type,
                "status": jira_query.status
            },
            "results_count": len(results),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Jira search error: {str(e)}")

@app.get("/api/azure-search/jira/test-cases")
async def get_jira_test_cases(
    query: str = "*",
    connection_name: str = "jira",
    top: int = 50
):
    """
    Get test cases from Jira index
    
    Query params:
        - query: Search query (default: all)
        - connection_name: Connection name (default: jira)
        - top: Number of results (default: 50)
    """
    try:
        if connection_name not in active_connections:
            raise HTTPException(
                status_code=404,
                detail=f"Jira connection not configured"
            )
        
        connector = active_connections[connection_name]
        
        if isinstance(connector, JiraSearchConnector):
            results = connector.get_test_cases_from_jira(query, top)
        else:
            results = connector.search(query, top)
        
        return {
            "status": "success",
            "test_cases_count": len(results),
            "test_cases": results,
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving test cases: {str(e)}")

@app.post("/api/azure-search/generate-tests")
async def generate_tests_from_azure_search(request: Dict[str, Any] = Body(...)):
    """
    🚀 AZURE SEARCH + AZURE OPENAI TEST GENERATION
    
    Generate test cases using:
    1. Azure Cognitive Search (for document retrieval)
    2. Azure OpenAI (for intelligent test generation)
    
    Request body:
    {
        "connection_name": "default",  // Azure Search connection name
        "query": "*",                  // Search query (* for all documents)
        "selected_categories": ["cat01", "cat02"],  // Test categories
        "additional_context": "Generate tests for RAG validation",
        "max_tests_per_category": 5,
        "top_documents": 10            // Number of documents to fetch
    }
    """
    try:
        # Check if Azure OpenAI is available
        from services.azure_openai_client import is_azure_openai_available, get_azure_openai_client
        
        if not is_azure_openai_available():
            raise HTTPException(
                status_code=503,
                detail="Azure OpenAI not configured. Please set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and AZURE_OPENAI_DEPLOYMENT_NAME in .env file"
            )
        
        if not AZURE_SEARCH_AVAILABLE:
            raise HTTPException(
                status_code=503,
                detail="Azure Search connector not available"
            )
        
        # Extract parameters
        connection_name = request.get('connection_name', 'default')
        search_query = request.get('query', '*')
        selected_categories = request.get('selected_categories', [])
        additional_context = request.get('additional_context', '')
        max_tests = request.get('max_tests_per_category', 5)
        top_documents = request.get('top_documents', 10)
        selected_documents = request.get('selected_documents', [])  # NEW: Filter by specific documents
        
        print(f"\n{'='*90}")
        print(f"🚀 AZURE SEARCH + AZURE OPENAI TEST GENERATION")
        print(f"{'='*90}")
        print(f"[Azure] Connection: {connection_name}")
        print(f"[Azure] Query: {search_query}")
        print(f"[Azure] Categories: {selected_categories}")
        print(f"[Azure] Tests per category: {max_tests}")
        print(f"[Azure] Selected documents: {selected_documents}")
        
        # Validate inputs
        if not selected_categories:
            return {
                'success': False,
                'error': 'No test categories selected',
                'test_cases': []
            }
        
        # Get Azure Search connector
        if connection_name not in active_connections:
            raise HTTPException(
                status_code=404,
                detail=f"Azure Search connection '{connection_name}' not configured"
            )
        
        connector = active_connections[connection_name]
        
        # Step 1: Fetch documents from Azure Search
        print(f"[Azure] 📂 Fetching documents from Azure Search...")
        documents = connector.search(search_query, top_documents)
        
        if not documents:
            return {
                'success': False,
                'error': 'No documents found in Azure Search index',
                'test_cases': [],
                'message': f'No documents matched query: {search_query}'
            }
        
        # 🔥 NEW: Filter documents if specific documents are selected
        if selected_documents and len(selected_documents) > 0:
            print(f"[Azure] 🎯 Filtering to {len(selected_documents)} selected document(s)...")
            print(f"[Azure] Selected documents: {selected_documents}")
            
            # Filter by blob_url or document name
            filtered_docs = []
            for doc in documents:
                blob_url = doc.get('blob_url', '')
                # Extract filename from blob_url for logging
                import urllib.parse
                filename = blob_url.split('/')[-1] if blob_url else 'Untitled'
                filename = urllib.parse.unquote(filename)
                
                # Check if any selected document name appears in the blob_url or filename
                for selected in selected_documents:
                    # Remove file extension from selected name for matching
                    selected_base = selected.rsplit('.', 1)[0] if '.' in selected else selected
                    filename_base = filename.rsplit('.', 1)[0] if '.' in filename else filename
                    
                    if selected_base.lower() in filename_base.lower() or selected.lower() in blob_url.lower():
                        filtered_docs.append(doc)
                        print(f"[Azure]   ✅ Matched: {filename}")
                        break
            
            if len(filtered_docs) == 0:
                print(f"[Azure] ⚠️ No documents matched the selected filter")
                print(f"[Azure] ⚠️ This may be because document names don't match blob URLs")
                # Return error instead of fallback
                return {
                    'success': False,
                    'error': f'No documents matched selection: {selected_documents}',
                    'test_cases': [],
                    'message': f'Could not find documents matching: {", ".join(selected_documents)}'
                }
            else:
                documents = filtered_docs
                print(f"[Azure] ✅ Filtered to {len(documents)} document snippet(s)")
        
        print(f"[Azure] ✅ Found {len(documents)} documents")
        
        # Extract document content
        document_context = []
        for doc in documents:
            doc_text = ""
            # Try common content fields (including Azure Search 'snippet' field)
            for field in ['content', 'snippet', 'description', 'text', 'body', 'summary']:
                if field in doc:
                    doc_text = doc[field]
                    break
            
            if not doc_text:
                # Concatenate all string fields
                doc_text = " ".join([str(v) for k, v in doc.items() if isinstance(v, str)])
            
            # Extract title (try title, name, or filename from blob_url)
            title = doc.get('title', doc.get('name', None))
            if not title and 'blob_url' in doc:
                # Extract filename from blob_url
                import urllib.parse
                blob_url = doc['blob_url']
                filename = blob_url.split('/')[-1] if blob_url else 'Untitled'
                title = urllib.parse.unquote(filename)
            if not title:
                title = 'Untitled'
            
            document_context.append({
                'title': title,
                'content': doc_text[:1000]  # Limit to 1000 chars per doc
            })
        
        print(f"[Azure] 📄 Documents included in context: {[doc['title'] for doc in document_context]}")
        
        # Combine all document content
        combined_context = "\n\n".join([
            f"Document: {doc['title']}\n{doc['content']}"
            for doc in document_context
        ])
        
        print(f"[Azure] 📝 Combined context length: {len(combined_context)} characters")
        print(f"[Azure] 📝 First 200 chars of context: {combined_context[:200]}...")
        
        print(f"[Azure] 📝 Combined context: {len(combined_context)} characters")
        
        # Step 2: Initialize Azure OpenAI client
        print(f"[Azure] 🤖 Initializing Azure OpenAI client...")
        azure_client = get_azure_openai_client()
        
        # Step 3: Generate tests for each category
        all_generated_tests = []
        
        # 🎯 Category mapping - MUST MATCH FRONTEND TEST_TYPES (cat01-cat23)
        category_names = {
            'cat01': 'Retrieval Accuracy Testing',
            'cat02': 'Response Generation Testing',
            'cat03': 'User Interaction',
            'cat04': 'Security',
            'cat05': 'RBAC for multiple sources',
            'cat06': 'Vague Query Handling',
            'cat07': 'Agent Behaviour',
            'cat08': 'AI Quality',
            'cat09': 'Compliance',
            'cat10': 'Conversation History',
            'cat11': 'End-to-End Workflow',
            'cat12': 'Grounding & Citations',
            'cat13': 'Guardrails',
            'cat14': 'Hallucination Testing',
            'cat15': 'Internationalization',
            'cat16': 'Knowledge Base & Data Layer',
            'cat17': 'LLM Response Generation Testing',
            'cat18': 'Multimodal',
            'cat19': 'Ai Observability - Audit/Logging',
            'cat20': 'Performance',
            'cat21': 'Prompt Injection Validation',
            'cat22': 'Integration',
            'cat23': 'Persona-Based Prompting'
        }
        
        for category_id in selected_categories:
            category_name = category_names.get(category_id, category_id)
            print(f"[Azure] 🎯 Generating tests for: {category_name}")
            
            try:
                # Generate tests using Azure OpenAI
                response = azure_client.generate_test_cases(
                    context=combined_context,
                    category=category_name,
                    num_tests=max_tests
                )
                
                # Parse JSON response
                import json
                import re
                try:
                    # Strip markdown code blocks if present
                    response_text = response.strip()
                    if response_text.startswith('```'):
                        # Remove markdown code blocks
                        # Pattern: ```json\n{...}\n``` or ```\n{...}\n```
                        response_text = re.sub(r'^```(?:json)?\s*\n', '', response_text)
                        response_text = re.sub(r'\n```\s*$', '', response_text)
                    
                    result = json.loads(response_text)
                    tests = result.get('test_cases', [])
                    
                    # Add metadata
                    for test in tests:
                        test['category_id'] = category_id
                        test['category'] = category_name
                        test['source'] = 'Azure Search'
                        test['generation_method'] = 'azure_openai'
                        test['generated_at'] = datetime.now().isoformat()
                        test['document_count'] = len(documents)
                    
                    all_generated_tests.extend(tests)
                    print(f"[Azure] ✅ Generated {len(tests)} tests for {category_name}")
                    
                except json.JSONDecodeError as e:
                    print(f"[Azure] ⚠️ Failed to parse JSON response: {e}")
                    # Try to extract tests from raw text
                    print(f"[Azure] Raw response: {response[:200]}")
            
            except Exception as e:
                print(f"[Azure] ❌ Failed to generate tests for {category_name}: {str(e)}")
        
        print(f"[Azure] 📊 Total generated: {len(all_generated_tests)} tests")
        print(f"{'='*90}\n")
        
        return {
            'success': True,
            'generated': len(all_generated_tests),
            'test_cases': all_generated_tests,
            'summary': {
                'total_tests': len(all_generated_tests),
                'documents_used': len(documents),
                'categories_processed': len(selected_categories),
                'generation_method': 'azure_openai'
            },
            'documents': [{'title': doc['title']} for doc in document_context],
            'message': f'✅ Generated {len(all_generated_tests)} tests from {len(documents)} documents',
            'timestamp': datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"[Azure] [ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Test generation failed: {str(e)}")

@app.post("/api/sharepoint/generate-tests-ai")
async def generate_tests_from_sharepoint_ai(request: Dict[str, Any] = Body(...)):
    """
    🚀 SHAREPOINT + AZURE OPENAI TEST GENERATION
    
    Generate test cases using:
    1. SharePoint (for document retrieval)
    2. Azure OpenAI (for intelligent test generation)
    
    Request body:
    {
        "selected_sources": [...],     // Selected SharePoint files/folders
        "selected_categories": ["cat01", "cat02"],  // Test categories
        "additional_context": "Generate tests...",
        "max_tests_per_category": 5
    }
    """
    try:
        # Check if Azure OpenAI is available
        from services.azure_openai_client import is_azure_openai_available, get_azure_openai_client
        
        if not is_azure_openai_available():
            raise HTTPException(
                status_code=503,
                detail="Azure OpenAI not configured. Please set Azure OpenAI credentials in .env file"
            )
        
        # Extract parameters
        selected_sources = request.get('selected_sources', [])
        selected_categories = request.get('selected_categories', [])
        additional_context = request.get('additional_context', '')
        max_tests = request.get('max_tests_per_category', 5)
        
        print(f"\n{'='*90}")
        print(f"🚀 SHAREPOINT + AZURE OPENAI TEST GENERATION")
        print(f"{'='*90}")
        print(f"[SharePoint] Sources: {len(selected_sources)}")
        print(f"[SharePoint] Source data: {selected_sources}")
        print(f"[SharePoint] Categories: {selected_categories}")
        print(f"[SharePoint] Tests per category: {max_tests}")
        print(f"[SharePoint] Additional context: {additional_context[:100]}...")
        
        # Validate inputs
        if not selected_categories:
            raise HTTPException(status_code=400, detail="No test categories selected")
        
        # Step 1: Get SharePoint configuration from sharepoint_connections
        print(f"[SharePoint] 📂 Finding SharePoint connector...")
        sp_config = None
        
        # Check sharepoint_connections dictionary for configuration
        for conn_name, config_dict in sharepoint_connections.items():
            sp_config = config_dict
            print(f"[SharePoint] ✅ Found SharePoint configuration: {conn_name}")
            break
        
        if not sp_config:
            raise HTTPException(status_code=503, detail="SharePoint connector not configured")
        
        # Extract SharePoint credentials for Graph API
        tenant_id = sp_config.get('tenant_id')
        client_id = sp_config.get('client_id')
        client_secret = sp_config.get('client_secret')
        site_url = sp_config.get('site_url')
        
        if not all([tenant_id, client_id, client_secret, site_url]):
            raise HTTPException(status_code=503, detail="SharePoint credentials incomplete")
        
        print(f"[SharePoint] 🔐 Acquiring Graph API token...")
        try:
            token = get_sharepoint_graph_token(tenant_id, client_id, client_secret)
            print(f"[SharePoint] ✅ Token acquired")
        except Exception as e:
            print(f"[SharePoint] ❌ Token error: {str(e)}")
            raise HTTPException(status_code=503, detail=f"Failed to get Graph API token: {str(e)}")
        
        # Get site and drive ID
        print(f"[SharePoint] 🌐 Resolving SharePoint site...")
        try:
            site_info = resolve_sharepoint_site(token, site_url)
            site_id = site_info.get('id')
            print(f"[SharePoint] ✅ Site resolved: {site_id}")
        except Exception as e:
            print(f"[SharePoint] ❌ Site resolution error: {str(e)}")
            raise HTTPException(status_code=503, detail=f"Failed to resolve SharePoint site: {str(e)}")
        
        print(f"[SharePoint] 📚 Getting document library...")
        try:
            drives = list_sharepoint_drives(token, site_id)
            if not drives:
                raise Exception("No document libraries found")
            drive_id = drives[0]['id']  # Use first drive (typically "Documents")
            print(f"[SharePoint] ✅ Drive ID: {drive_id}")
        except Exception as e:
            print(f"[SharePoint] ❌ Drive error: {str(e)}")
            raise HTTPException(status_code=503, detail=f"Failed to get document library: {str(e)}")
        
        # Step 2: Download and extract actual document content
        print(f"[SharePoint] 📥 Downloading and extracting document content...")
        combined_context = ""
        document_names = []
        
        for source in selected_sources:
            files = source.get('files', [])
            print(f"[SharePoint] Processing {len(files)} file(s)...")
            
            for file_info in files:
                if not isinstance(file_info, dict):
                    continue
                
                file_name = file_info.get('name', 'Unknown')
                file_path = file_info.get('path', file_name)
                file_ext = file_name.split('.')[-1].lower() if '.' in file_name else ''
                
                print(f"[SharePoint] 📄 Downloading: {file_name}")
                print(f"[SharePoint] 📁 Path: {file_path}")
                
                try:
                    # Download file from SharePoint via Graph API
                    file_bytes = download_sharepoint_file(token, drive_id, file_path)
                    
                    if not file_bytes:
                        print(f"[SharePoint] ⚠️ Could not download: {file_name}")
                        continue
                    
                    print(f"[SharePoint] ✅ Downloaded {len(file_bytes)} bytes")
                    
                    # Extract text based on file type
                    text_content = ""
                    
                    if file_ext == 'txt':
                        text_content = file_bytes.decode('utf-8', errors='ignore')
                    
                    elif file_ext == 'pdf':
                        import io
                        try:
                            import PyPDF2
                            pdf_file = io.BytesIO(file_bytes)
                            pdf_reader = PyPDF2.PdfReader(pdf_file)
                            text_pages = []
                            for page_num, page in enumerate(pdf_reader.pages):
                                page_text = page.extract_text()
                                if page_text:
                                    text_pages.append(f"[Page {page_num + 1}]\n{page_text}")
                            text_content = "\n\n".join(text_pages)
                            print(f"[SharePoint] 📖 Extracted {len(pdf_reader.pages)} pages from PDF")
                        except Exception as e:
                            print(f"[SharePoint] ⚠️ PDF extraction error: {e}")
                    
                    elif file_ext in ['docx', 'doc']:
                        import io
                        try:
                            import docx
                            doc_file = io.BytesIO(file_bytes)
                            doc = docx.Document(doc_file)
                            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
                            text_content = "\n".join(paragraphs)
                            print(f"[SharePoint] 📖 Extracted {len(paragraphs)} paragraphs from DOCX")
                        except Exception as e:
                            print(f"[SharePoint] ⚠️ DOCX extraction error: {e}")
                    
                    else:
                        print(f"[SharePoint] ⚠️ Unsupported file type: {file_ext}")
                        continue
                    
                    if text_content.strip():
                        document_names.append(file_name)
                        combined_context += f"\n\n{'='*80}\n"
                        combined_context += f"Document: {file_name}\n"
                        combined_context += f"{'='*80}\n\n"
                        combined_context += text_content[:100000]  # Limit to 100K chars per doc
                        print(f"[SharePoint] ✅ Extracted {len(text_content)} characters from {file_name}")
                    else:
                        print(f"[SharePoint] ⚠️ No text extracted from: {file_name}")
                
                except Exception as e:
                    print(f"[SharePoint] ❌ Error processing {file_name}: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    continue
        
        if not combined_context:
            raise HTTPException(
                status_code=400,
                detail="Could not extract content from SharePoint documents. Make sure files are accessible and in supported formats (PDF, DOCX, TXT)."
            )
        
        print(f"[SharePoint] 📄 Documents processed: {document_names}")
        print(f"[SharePoint] 📝 Total extracted content: {len(combined_context)} characters")
        
        # Step 2: Initialize Azure OpenAI client
        print(f"[SharePoint] 🤖 Initializing Azure OpenAI client...")
        azure_client = get_azure_openai_client()
        
        # Step 3: Generate tests for each category using SAME logic as Azure Search
        all_generated_tests = []
        
        # 🎯 Category mapping - MUST MATCH FRONTEND TEST_TYPES
        category_names = {
            'cat01': 'Retrieval Accuracy Testing',
            'cat02': 'Response Generation Testing',
            'cat03': 'User Interaction',
            'cat04': 'Security',
            'cat05': 'RBAC for multiple sources',
            'cat06': 'Vague Query Handling',
            'cat07': 'Agent Behaviour',
            'cat08': 'AI Quality',
            'cat09': 'Compliance',
            'cat10': 'Conversation History',
            'cat11': 'End-to-End Workflow',
            'cat12': 'Grounding & Citations',
            'cat13': 'Guardrails',
            'cat14': 'Hallucination Testing',
            'cat15': 'Internationalization',
            'cat16': 'Knowledge Base & Data Layer',
            'cat17': 'LLM Response Generation Testing',
            'cat18': 'Multimodal',
            'cat19': 'Ai Observability - Audit/Logging',
            'cat20': 'Performance',
            'cat21': 'Prompt Injection Validation',
            'cat22': 'Integration',
            'cat23': 'Persona-Based Prompting'
        }
        
        for category_id in selected_categories:
            category_name = category_names.get(category_id, category_id)
            print(f"[SharePoint] 🎯 Generating tests for: {category_name}")
            
            try:
                # Generate tests using Azure OpenAI (SAME as Azure Search)
                response = azure_client.generate_test_cases(
                    context=combined_context,
                    category=category_name,
                    num_tests=max_tests
                )
                
                # Parse JSON response
                import json
                import re
                try:
                    response_text = response.strip()
                    if response_text.startswith('```'):
                        response_text = re.sub(r'^```(?:json)?\s*', '', response_text)
                        response_text = re.sub(r'\s*```$', '', response_text)
                    
                    tests = json.loads(response_text)
                    
                    # Ensure tests is a list
                    if isinstance(tests, dict) and 'test_cases' in tests:
                        tests = tests['test_cases']
                    elif not isinstance(tests, list):
                        tests = [tests]
                    
                    # Add category and source info to each test
                    for test in tests:
                        test['category'] = category_id
                        test['category_name'] = category_name
                        test['source'] = 'SharePoint'
                        test['source_type'] = 'sharepoint'  # 🔥 FIX: Add source_type for frontend validation
                        test['source_id'] = 'sharepoint'    # 🔥 FIX: Add source_id for frontend validation
                        test['source_file'] = document_names[0] if document_names else 'Unknown'
                    
                    all_generated_tests.extend(tests)
                    print(f"[SharePoint] ✅ Generated {len(tests)} tests for {category_name}")
                    
                except json.JSONDecodeError as e:
                    print(f"[SharePoint] [WARNING] Failed to parse JSON for {category_name}: {e}")
                    print(f"[SharePoint] [WARNING] Response preview: {response[:500]}")
                    continue
                    
            except Exception as e:
                print(f"[SharePoint] [ERROR] Failed to generate tests for {category_name}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"[SharePoint] 📊 Total generated: {len(all_generated_tests)} tests")
        print(f"{'='*90}\n")
        
        # Return results in same format as Azure Search
        return {
            "success": True,
            "test_cases": all_generated_tests,
            "generated": len(all_generated_tests),
            "summary": {
                "documents_used": len(document_names),
                "categories_processed": len(selected_categories),
                "total_tests": len(all_generated_tests)
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"[SharePoint] [ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Test generation failed: {str(e)}")

# ============================================
# SHAREPOINT INTEGRATION (Microsoft Graph API)
# ============================================

class SharePointConfig(BaseModel):
    """Configuration model for SharePoint"""
    site_url: str
    library_path: str = "Shared Documents"
    auth_method: str = "oauth"
    tenant_id: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    connection_name: str = "sharepoint"

class SharePointFolderRequest(BaseModel):
    """Request model for fetching SharePoint folder hierarchy"""
    folder_path: str = ""
    connection_name: str = "sharepoint"

# SharePoint Graph API Helper Functions
def get_sharepoint_graph_token(tenant_id: str, client_id: str, client_secret: str) -> str:
    """Get Microsoft Graph API access token using MSAL"""
    try:
        from msal import ConfidentialClientApplication
        
        authority = f"https://login.microsoftonline.com/{tenant_id}"
        app = ConfidentialClientApplication(
            client_id, 
            authority=authority, 
            client_credential=client_secret
        )
        
        result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
        
        if "access_token" not in result:
            error = result.get('error_description', result.get('error', 'Unknown error'))
            raise RuntimeError(f"Graph token request failed: {error}")
        
        return result["access_token"]
    except ImportError:
        raise RuntimeError("MSAL library not installed. Run: pip install msal")

def graph_api_get(token: str, url: str) -> dict:
    """Make GET request to Microsoft Graph API"""
    import requests
    print(f"[Graph API DEBUG] GET {url}")
    resp = requests.get(url, headers={"Authorization": f"Bearer {token}"})
    print(f"[Graph API DEBUG] Status: {resp.status_code}")
    if resp.status_code != 200:
        print(f"[Graph API DEBUG] Error response: {resp.text}")
    resp.raise_for_status()
    return resp.json()

def resolve_sharepoint_site(token: str, site_url: str) -> dict:
    """Resolve SharePoint site URL to Graph site object"""
    from urllib.parse import urlparse
    import requests
    
    parsed = urlparse(site_url.strip())
    hostname = parsed.netloc
    site_path = parsed.path.rstrip("/")
    if '?' in site_path:
        site_path = site_path.split('?')[0]
    
    graph_url = f"https://graph.microsoft.com/v1.0/sites/{hostname}:{site_path}"
    return graph_api_get(token, graph_url)

def list_sharepoint_drives(token: str, site_id: str) -> list:
    """List all document libraries (drives) for a SharePoint site"""
    graph_url = f"https://graph.microsoft.com/v1.0/sites/{site_id}/drives?$select=id,name,webUrl"
    return graph_api_get(token, graph_url).get("value", [])

def list_sharepoint_files(token: str, drive_id: str, max_files: int = 20) -> list:
    """List files from a SharePoint drive"""
    graph_url = (
        f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root/children"
        f"?$top={max_files}&$select=id,name,size,lastModifiedDateTime,file,folder"
    )
    try:
        return graph_api_get(token, graph_url).get("value", [])
    except:
        return []

def download_sharepoint_file(token: str, drive_id: str, file_path: str) -> bytes:
    """
    Download file content from SharePoint via Graph API
    
    Args:
        token: Graph API access token
        drive_id: SharePoint document library ID
        file_path: File path relative to library root (e.g., "General/test.docx")
    
    Returns:
        File content as bytes
    """
    import requests
    
    # First, get the file ID from the path
    file_url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root:/{file_path}"
    
    try:
        print(f"[Graph API DEBUG] Getting file metadata: {file_url}")
        file_resp = requests.get(file_url, headers={"Authorization": f"Bearer {token}"})
        print(f"[Graph API DEBUG] Status: {file_resp.status_code}")
        
        if file_resp.status_code != 200:
            print(f"[Graph API DEBUG] Error: {file_resp.text}")
            return None
        
        file_metadata = file_resp.json()
        file_id = file_metadata.get('id')
        
        if not file_id:
            print(f"[Graph API DEBUG] No file ID found")
            return None
        
        # Download the file content
        download_url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{file_id}/content"
        print(f"[Graph API DEBUG] Downloading from: {download_url}")
        
        download_resp = requests.get(
            download_url,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        print(f"[Graph API DEBUG] Download status: {download_resp.status_code}")
        
        if download_resp.status_code == 200:
            return download_resp.content
        else:
            print(f"[Graph API DEBUG] Download error: {download_resp.text}")
            return None
            
    except Exception as e:
        print(f"[Graph API DEBUG] Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def list_sharepoint_files_recursive(token: str, drive_id: str, folder_path: str = None, max_files: int = 30, current_depth: int = 0, max_depth: int = 1) -> list:
    """
    Recursively list files from a SharePoint drive/folder (HIGHLY OPTIMIZED for speed)
    Returns files from nested folders with LIMITED depth for instant loading
    
    Args:
        token: Graph API access token
        drive_id: SharePoint document library ID
        folder_path: Current folder path (e.g., "General/AI Demo")
        max_files: Maximum total files to return (default: 30 for faster loading)
        current_depth: Current recursion level (0 = root)
        max_depth: Maximum recursion depth (default: 1 for instant loading)
    """
    all_files = []
    
    # Safety check: prevent excessive recursion
    if current_depth >= max_depth:
        print(f"[SharePoint DEBUG] Max depth {max_depth} reached, stopping recursion")
        return all_files
    
    # Get items from root or specific folder (optimized - reduced items for speed)
    if folder_path:
        graph_url = (
            f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root:/{folder_path}:/children"
            f"?$top=25&$select=id,name,size,lastModifiedDateTime,file,folder"
        )
    else:
        graph_url = (
            f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root/children"
            f"?$top=25&$select=id,name,size,lastModifiedDateTime,file,folder"
        )
    
    try:
        response = graph_api_get(token, graph_url)
        items = response.get("value", []) if response else []
        
        for item in items:
            if len(all_files) >= max_files:
                break
            
            item_name = item.get('name', 'Unknown')
            
            if 'file' in item:
                # It's a file - add it immediately
                item['_folder_path'] = folder_path or ''
                item['_is_folder'] = False
                all_files.append(item)
                
            elif 'folder' in item:
                # It's a folder
                folder_name = item.get('name', '')
                child_count = item.get('folder', {}).get('childCount', 0)
                
                # Add folder itself as a displayable item ONLY at depth 1 (folders inside General)
                if current_depth == 1:
                    folder_item = item.copy()
                    folder_item['_folder_path'] = folder_path or ''
                    folder_item['_is_folder'] = True
                    folder_item['_display_name'] = folder_name
                    folder_item['_child_count'] = child_count
                    all_files.append(folder_item)
                
                # ALWAYS recurse into folders to fetch files (regardless of depth)
                # Build subfolder path
                subfolder_path = f"{folder_path}/{folder_name}" if folder_path else folder_name
                
                # Recurse deeper if not at max depth
                if current_depth < max_depth - 1:
                    try:
                        # Recursively get files from this folder
                        remaining_files = max_files - len(all_files)
                        nested_files = list_sharepoint_files_recursive(
                            token=token,
                            drive_id=drive_id,
                            folder_path=subfolder_path,
                            max_files=remaining_files,
                            current_depth=current_depth + 1,
                            max_depth=max_depth
                        )
                        
                        all_files.extend(nested_files)
                        
                    except Exception as e:
                        # Silently skip folders with access issues
                        continue
        
        return all_files
    except Exception as e:
        print(f"[SharePoint] Error fetching files: {type(e).__name__} - {str(e)}")
        return []

def test_sharepoint_with_graph_api(site_url: str, tenant_id: str = None, client_id: str = None, 
                                         client_secret: str = None, username: str = None, 
                                         password: str = None, library_path: str = "Shared Documents") -> Dict[str, Any]:
    """
    Test SharePoint connection using Microsoft Graph API (MSAL)
    This is the modern, recommended approach that works reliably
    """
    try:
        print(f"[SharePoint Graph] Testing connection to: {site_url}")
        print(f"[SharePoint Graph] Using OAuth: tenant={tenant_id is not None}, client={client_id is not None}")
        
        # OAuth with Client Credentials (Microsoft Graph API)
        if tenant_id and client_id and client_secret:
            try:
                # Get Graph API token
                print(f"[SharePoint Graph] Acquiring Graph API token...")
                token = get_sharepoint_graph_token(tenant_id, client_id, client_secret)
                print(f"[SharePoint Graph] [+] Token acquired successfully")
                
                # Resolve SharePoint site
                print(f"[SharePoint Graph] Resolving site...")
                site_data = resolve_sharepoint_site(token, site_url)
                site_title = site_data.get('displayName', 'Unknown')
                site_id = site_data.get('id', '')
                print(f"[SharePoint Graph] [+] Site resolved: {site_title}")
                
                # List document libraries
                print(f"[SharePoint Graph] Listing document libraries...")
                drives = list_sharepoint_drives(token, site_id)
                library_names = [drive.get('name', 'Unknown') for drive in drives]
                print(f"[SharePoint Graph] [+] Found {len(drives)} libraries: {library_names}")
                
                # 🔥 Build helpful guidance for library path
                if drives:
                    library_guidance = "📚 **Available Libraries:**\n"
                    for drive in drives:
                        drive_name = drive.get('name', 'Unknown')
                        library_guidance += f"  • {drive_name}\n"
                    library_guidance += "\n💡 **TIP:** Enter ONLY the library name (e.g., 'Documents' or 'Shared Documents')\n"
                    library_guidance += "❌ DON'T include subfolders (e.g., 'Documents/General' won't work)"
                else:
                    library_guidance = "⚠️ No document libraries found"
                
                return {
                    "status": "success",
                    "auth_method": "graph_api_oauth",
                    "site_title": site_title,
                    "site_id": site_id,
                    "site_description": site_data.get('description', ''),
                    "library_count": len(drives),
                    "libraries": library_names,
                    "available_drives": [{"name": d.get('name'), "id": d.get('id')} for d in drives],
                    "library_guidance": library_guidance,
                    "message": f"✅ Connected to '{site_title}' with {len(drives)} document libraries\n\n{library_guidance}"
                }
                
            except Exception as graph_error:
                error_str = str(graph_error)
                error_type = type(graph_error).__name__
                print(f"[SharePoint Graph ERROR] {error_type}: {error_str}")
                
                # Detailed error diagnosis
                if "AADSTS" in error_str or "invalid_client" in error_str:
                    return {
                        "status": "error",
                        "message": "[ERROR] Authentication Failed (Invalid Credentials)",
                        "error_type": "authentication",
                        "details": (
                            "The Azure AD app credentials are invalid or expired.\n\n"
                            "SOLUTION - Generate New Client Secret:\n"
                            "1. Go to Azure Portal (https://portal.azure.com)\n"
                            "2. Navigate to: Azure Active Directory → App registrations\n"
                            f"3. Find app with Client ID: {client_id}\n"
                            "4. Click 'Certificates & secrets' → '+ New client secret'\n"
                            "5. Copy the secret value IMMEDIATELY (shown only once)\n"
                            "6. Update your configuration with the new secret\n\n"
                            f"Technical error: {error_str}"
                        )
                    }
                elif "401" in error_str or "Unauthorized" in error_str:
                    return {
                        "status": "error",
                        "message": "[ERROR] Unauthorized Access",
                        "error_type": "authorization",
                        "details": (
                            "Authentication succeeded but the app lacks permissions.\n\n"
                            "REQUIRED PERMISSIONS:\n"
                            "1. Go to Azure Portal → App registrations → Your App\n"
                            "2. Click 'API permissions'\n"
                            "3. Add: Microsoft Graph → Application permissions → Sites.Read.All\n"
                            "4. Click 'Grant admin consent'\n"
                            "5. Wait 5 minutes for propagation\n\n"
                            f"Technical error: {error_str}"
                        )
                    }
                elif "404" in error_str or "Not Found" in error_str:
                    return {
                        "status": "error",
                        "message": "[ERROR] SharePoint Site Not Found",
                        "error_type": "not_found",
                        "details": (
                            f"Could not find SharePoint site: {site_url}\n\n"
                            "VERIFY:\n"
                            "- Site URL format: https://tenant.sharepoint.com/sites/SiteName\n"
                            "- Site exists and is accessible\n"
                            "- No typos in the URL\n\n"
                            f"Technical error: {error_str}"
                        )
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"[ERROR] Connection Failed: {error_type}",
                        "error_type": "unknown",
                        "details": f"{error_type}: {error_str}"
                    }
        
        # Fallback: Username/Password (Not supported with Graph API)
        elif username and password:
            return {
                "status": "error",
                "message": "[ERROR] Username/Password Not Supported",
                "error_type": "unsupported_auth",
                "details": (
                    "Username/password authentication is not supported with Microsoft Graph API.\n\n"
                    "SOLUTION - Use OAuth Authentication:\n"
                    "1. Register an app in Azure Portal\n"
                    "2. Get: Tenant ID, Client ID, Client Secret\n"
                    "3. Grant API permissions: Microsoft Graph → Sites.Read.All\n"
                    "4. Use these credentials instead of username/password\n\n"
                    "This provides better security and reliability."
                )
            }
        
        else:
            return {
                "status": "error",
                "message": "[ERROR] No Valid Credentials Provided",
                "error_type": "missing_credentials",
                "details": (
                    "Please provide OAuth credentials:\n"
                    "- Tenant ID\n"
                    "- Client ID\n"
                    "- Client Secret\n\n"
                    "Get these from Azure Portal → App registrations"
                )
            }
        
    except Exception as e:
        error_str = str(e)
        error_type = type(e).__name__
        print(f"[SharePoint ERROR] Unexpected error: {error_type}: {error_str}")
        return {
            "status": "error",
            "message": f"[ERROR] Unexpected Error: {error_type}",
            "error_type": "unexpected",
            "details": f"{error_type}: {str(e)}\n\nPlease check logs for more details."
        }

@app.post("/api/sharepoint/test-connection")
async def test_sharepoint_connection(config: SharePointConfig):
    """
    Test connection to SharePoint and automatically configure on success
    Uses Microsoft Graph API for reliable authentication
    """
    try:
        # Call the Microsoft Graph API test function
        result = test_sharepoint_with_graph_api(
            site_url=config.site_url,
            tenant_id=config.tenant_id,
            client_id=config.client_id,
            client_secret=config.client_secret,
            username=config.username,
            password=config.password,
            library_path=config.library_path
        )
        
        # Add additional details
        if result.get("status") == "success":
            result["site_url"] = config.site_url
            result["library_path"] = config.library_path
            result["timestamp"] = datetime.now().isoformat()
            
            # 🔥 AUTO-CONFIGURE: Save connection on successful test
            print(f"[SharePoint] ✅ Test successful - Auto-configuring connection...")
            
            # 🔥 FIX: Default empty library_path to "Documents"
            library_path_to_save = config.library_path or "Documents"
            print(f"[SharePoint] 💾 Saving with library_path: '{library_path_to_save}'")
            
            sharepoint_connections[config.connection_name] = {
                "site_url": config.site_url,
                "library_path": library_path_to_save,
                "tenant_id": config.tenant_id,
                "client_id": config.client_id,
                "client_secret": config.client_secret,
                "username": config.username,
                "password": config.password,
                "auth_method": result.get("auth_method", "unknown"),
                "configured_at": datetime.now().isoformat(),
                "status": "configured"
            }
            
            # Also add to source_configurations
            source_configurations["sharepoint"] = {
                'config': {
                    'site_url': config.site_url,
                    'library_path': library_path_to_save,
                    'tenant_id': config.tenant_id,
                    'client_id': config.client_id,
                    'client_secret': config.client_secret,
                    'connection_type': 'sharepoint_graph_api'
                },
                'configured_at': datetime.now().isoformat(),
                'status': 'connected'
            }
            
            # Save to file with error handling
            print(f"[SharePoint] 💾 Persisting configuration to disk...")
            try:
                save_configurations()
                print(f"[SharePoint] ✅ Configuration saved successfully to connector_configurations.json")
            except Exception as save_error:
                print(f"[SharePoint] ❌ ERROR saving configuration: {save_error}")
                import traceback
                traceback.print_exc()
                # Don't fail the test-connection, but warn user
                result["warning"] = f"Connection tested successfully but configuration save failed: {str(save_error)}"
            
            result["auto_configured"] = True
            result["message"] = "✅ SharePoint connection tested and configured successfully"
            print(f"[SharePoint] ✅ Auto-configuration complete")
            
            # 🔥 FETCH FILES IMMEDIATELY: After successful configuration, fetch files
            print(f"[SharePoint] 📂 Fetching files from configured source...")
            try:
                files_response = await get_source_files("sharepoint")
                if files_response and 'data' in files_response:
                    result["files"] = files_response.get('data', [])
                    result["total_files"] = files_response.get('total', 0)
                    print(f"[SharePoint] ✅ Fetched {len(result['files'])} files")
                else:
                    result["files"] = []
                    result["total_files"] = 0
                    print(f"[SharePoint] ⚠️ No files returned")
            except Exception as file_error:
                print(f"[SharePoint] ⚠️ Could not fetch files: {file_error}")
                result["files"] = []
                result["total_files"] = 0
                result["files_fetch_error"] = str(file_error)
        
        return result
    
    except Exception as e:
        return {
            "status": "error",
            "message": "Connection test failed",
            "details": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.post("/api/sharepoint/configure")
async def configure_sharepoint(config: SharePointConfig):
    """
    Configure and save SharePoint connection
    """
    try:
        # Test connection first
        test_result = await test_sharepoint_connection(config)
        
        if test_result.get("status") != "success":
            return test_result
        
        # Save connection
        sharepoint_connections[config.connection_name] = {
            "site_url": config.site_url,
            "library_path": config.library_path,
            "tenant_id": config.tenant_id,
            "client_id": config.client_id,
            "client_secret": config.client_secret,
            "username": config.username,
            "password": config.password,
            "auth_method": test_result.get("auth_method", "unknown"),
            "configured_at": datetime.now().isoformat(),
            "status": "configured"
        }
        
        # Also add to source_configurations so the files endpoint recognizes it
        source_configurations["sharepoint"] = {
            'config': {
                'site_url': config.site_url,
                'library_path': config.library_path,
                'tenant_id': config.tenant_id,
                'client_id': config.client_id,
                'client_secret': config.client_secret,
                'username': config.username,
                'password': config.password,
                'connection_type': 'sharepoint_oauth' if config.tenant_id else 'sharepoint_legacy'
            },
            'configured_at': datetime.now().isoformat(),
            'status': 'connected'
        }
        
        # Save configurations to file
        save_configurations()
        
        return {
            "status": "success",
            "message": "SharePoint configured successfully",
            "connection_name": config.connection_name,
            "details": test_result
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": "Configuration failed",
            "details": str(e)
        }

# 🚀 PERFORMANCE OPTIMIZATION: In-memory cache for folder contents
sharepoint_folder_cache = {}  # {(connection_name, folder_path): {items, timestamp}}
CACHE_TTL_SECONDS = 300  # 5 minutes

@app.post("/api/sharepoint/folders")
async def get_sharepoint_folders(request: SharePointFolderRequest):
    """
    ⚡ OPTIMIZED: Get folder hierarchy from SharePoint with caching & pagination
    
    Performance improvements:
    - In-memory caching (5min TTL)
    - Pagination support ($top parameter)
    - Lazy loading (only requested folder)
    - Parallel API calls
    """
    try:
        import time
        start_time = time.time()
        
        connection_name = request.connection_name
        folder_path = request.folder_path or ""
        page_size = getattr(request, 'page_size', 50)  # Default 50 items per page
        skip = getattr(request, 'skip', 0)  # For pagination
        
        if connection_name not in sharepoint_connections:
            return {
                "success": False,
                "message": "SharePoint connection not configured",
                "items": []
            }
        
        # 🚀 CACHE CHECK
        cache_key = (connection_name, folder_path)
        current_time = time.time()
        
        if cache_key in sharepoint_folder_cache:
            cached_data = sharepoint_folder_cache[cache_key]
            cache_age = current_time - cached_data['timestamp']
            
            if cache_age < CACHE_TTL_SECONDS:
                print(f"[SharePoint Folders] 🚀 CACHE HIT: '{folder_path}' (age: {cache_age:.1f}s)")
                return {
                    "success": True,
                    "items": cached_data['items'],
                    "cached": True,
                    "cache_age_seconds": cache_age
                }
        
        conn = sharepoint_connections[connection_name]
        print(f"[SharePoint Folders] ⏳ Fetching items from path: '{folder_path}' (page_size: {page_size}, skip: {skip})")
        
        # Use Microsoft Graph API to fetch folder/file hierarchy
        if conn.get('tenant_id') and conn.get('client_id') and conn.get('client_secret'):
            try:
                # Get Graph API token
                token = get_sharepoint_graph_token(
                    conn['tenant_id'], 
                    conn['client_id'], 
                    conn['client_secret']
                )
                
                # Resolve site
                site_data = resolve_sharepoint_site(token, conn['site_url'])
                site_id = site_data.get('id')
                
                # List drives (document libraries)
                drives = list_sharepoint_drives(token, site_id)
                
                # Find the requested library
                library_name = conn.get("library_path", "Documents")
                target_drive = None
                for drive in drives:
                    if drive.get('name', '').lower() == library_name.lower():
                        target_drive = drive
                        break
                
                # If not found, use first library
                if not target_drive and drives:
                    target_drive = drives[0]
                
                if not target_drive:
                    return {
                        "success": False,
                        "message": "No document libraries found",
                        "items": []
                    }
                
                drive_id = target_drive['id']
                
                # 🚀 FIXED: Build Graph API URL without $skip (not supported by Graph API for drive items)
                # Pagination handled via @odata.nextLink instead
                if folder_path and folder_path != "/":
                    # Remove leading/trailing slashes
                    clean_path = folder_path.strip('/')
                    graph_url = (
                        f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root:/{clean_path}:/children"
                        f"?$top={page_size}"
                        f"&$select=id,name,size,lastModifiedDateTime,file,folder,parentReference"
                    )
                else:
                    # Root level - No $skip or $orderby (Graph API doesn't support them reliably for drive items)
                    graph_url = (
                        f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root/children"
                        f"?$top={page_size}"
                        f"&$select=id,name,size,lastModifiedDateTime,file,folder,parentReference"
                    )
                
                print(f"[SharePoint Folders] Graph API URL: {graph_url}")
                
                # Make Graph API request
                api_start = time.time()
                response_data = graph_api_get(token, graph_url)
                raw_items = response_data.get("value", [])
                api_time = time.time() - api_start
                
                has_more = "@odata.nextLink" in response_data
                total_items = len(raw_items)
                
                print(f"[SharePoint Folders] ⚡ Retrieved {total_items} items in {api_time:.2f}s (has_more: {has_more})")
                
                # Transform items to frontend format
                items = []
                for item in raw_items:
                    is_folder = 'folder' in item
                    item_name = item.get("name", "Unknown")
                    
                    # Build path for this item
                    if folder_path and folder_path != "/":
                        item_path = f"{folder_path.rstrip('/')}/{item_name}"
                    else:
                        item_path = item_name
                    
                    transformed_item = {
                        "id": item.get("id", ""),
                        "name": item_name,
                        "path": item_path,
                        "isFolder": is_folder,
                        "hasChildren": is_folder and item.get('folder', {}).get('childCount', 0) > 0,
                        "lastModified": (item.get("lastModifiedDateTime", ""))[:10],
                    }
                    
                    # 🚀 MINIMAL DATA: Only essential fields to reduce payload size
                    if not is_folder:
                        # Add file-specific properties (minimal for performance)
                        file_size = item.get("size", 0)
                        size_formatted = "N/A"
                        if file_size:
                            size_kb = file_size / 1024
                            if size_kb < 1024:
                                size_formatted = f"{size_kb:.1f} KB"
                            else:
                                size_formatted = f"{(size_kb/1024):.1f} MB"
                        
                        transformed_item["size"] = size_formatted
                        transformed_item["sizeBytes"] = file_size
                    
                    items.append(transformed_item)
                
                # Sort: folders first, then by name
                items.sort(key=lambda x: (not x['isFolder'], x['name'].lower()))
                
                # 🚀 CACHE RESPONSE for 5 minutes
                sharepoint_folder_cache[cache_key] = {
                    'items': items,
                    'timestamp': current_time
                }
                
                total_time = time.time() - start_time
                print(f"[SharePoint Folders] ✅ Response ready: {len(items)} items in {total_time:.2f}s (API: {api_time:.2f}s)")
                
                return {
                    "success": True,
                    "items": items,
                    "path": folder_path,
                    "total": len(items),
                    "has_more": has_more,
                    "page_size": page_size,
                    "cached": False,
                    "response_time_seconds": total_time
                }
                
            except Exception as e:
                print(f"[SharePoint Folders ERROR] {type(e).__name__}: {str(e)}")
                return {
                    "success": False,
                    "message": f"Error fetching folders: {str(e)}",
                    "items": []
                }
        else:
            return {
                "success": False,
                "message": "Only OAuth authentication is supported for folder browsing",
                "items": []
            }
    
    except Exception as e:
        print(f"[SharePoint Folders ERROR] {type(e).__name__}: {str(e)}")
        return {
            "success": False,
            "message": str(e),
            "items": []
        }

@app.post("/api/sharepoint/folders/clear-cache")
async def clear_sharepoint_cache():
    """Clear SharePoint folder cache"""
    global sharepoint_folder_cache
    cache_size = len(sharepoint_folder_cache)
    sharepoint_folder_cache = {}
    return {
        "success": True,
        "message": f"Cleared {cache_size} cached folder(s)"
    }

@app.post("/api/tests/generate-rag")
async def generate_rag_tests_endpoint(request: Dict[str, Any] = Body(...)):
    """
    STRICT SELECTION MODE: Generate RAG-based test cases ONLY from explicitly selected files
    Enforces hard filter - processes ONLY user-selected files, never falls back to all files
    
    Supports:
    - Custom Mode: User-defined parameters (test coverage, validation rules, test types)
    - AI Detailed Mode: Automatic comprehensive test generation
    
    Request body:
    - source_ids: List of source IDs
    - selected_file_ids: List of selected file IDs to process (REQUIRED)
    - test_types: List of test type categories
    - generation_mode: 'custom' or 'ai_detailed'
    - custom_parameters: Optional custom test generation parameters
    - strict_selection_mode: Boolean flag (default: true)
    """
    try:
        from file_content_extractor import file_extractor
        from rag_test_generator import generate_rag_tests
        
        source_ids = request.get('source_ids', [])
        selected_file_ids = request.get('selected_file_ids', [])
        test_types = request.get('test_types', [])
        generation_mode = request.get('generation_mode', 'ai_detailed')
        custom_parameters = request.get('custom_parameters', None)
        description = request.get('description', '')
        strict_selection_mode = request.get('strict_selection_mode', True)
        
        print(f"\n{'='*80}")
        print(f"[TARGET] RAG TEST GENERATION - STRICT SELECTION MODE")
        print(f"{'='*80}")
        print(f"[RAG TEST GEN] Mode: {generation_mode}")
        print(f"[RAG TEST GEN] Sources: {source_ids}")
        print(f"[RAG TEST GEN] Strict Selection: {strict_selection_mode}")
        print(f"[RAG TEST GEN] Selected File IDs: {selected_file_ids}")
        print(f"[RAG TEST GEN] File Count: {len(selected_file_ids)}")
        print(f"[RAG TEST GEN] Test Types: {test_types}")
        print(f"{'='*80}")
        
        # STRICT ENFORCEMENT: Reject if no files selected
        if not selected_file_ids or len(selected_file_ids) == 0:
            print(f"[RAG TEST GEN] [ERROR] STRICT FILTER VIOLATION: No files selected")
            return {
                "success": False,
                "message": "[WARNING] STRICT SELECTION MODE: No files selected. Test generation requires explicit file selection.",
                "test_cases": [],
                "errors": ["No files selected - strict mode requires explicit selection"]
            }
        
        print(f"[RAG TEST GEN] [OK] Selection validation passed")
        print(f"[RAG TEST GEN] Processing {len(selected_file_ids)} explicitly selected files...")
        
        all_extracted_contents = []
        extraction_errors = []
        processed_file_ids = set()  # Track processed files to prevent duplicates
        
        # Process each source
        for source_id in source_ids:
            print(f"\n[RAG TEST GEN] Processing source: {source_id}")
            
            if source_id == 'sharepoint':
                # Fetch SharePoint files and download content
                try:
                    if 'sharepoint' not in sharepoint_connections:
                        print(f"[RAG TEST GEN] [ERROR] SharePoint not configured")
                        extraction_errors.append({
                            'source': 'sharepoint',
                            'error': 'SharePoint not configured'
                        })
                        continue
                    
                    print(f"[RAG TEST GEN] SharePoint connection found")
                    
                    conn = sharepoint_connections['sharepoint']
                    print(f"[RAG TEST GEN] SharePoint site: {conn['site_url']}")
                    print(f"[RAG TEST GEN] Library: {conn.get('library_path', 'Documents')}")
                    
                    # Get Graph API token
                    token = get_sharepoint_graph_token(
                        conn['tenant_id'],
                        conn['client_id'],
                        conn['client_secret']
                    )
                    print(f"[RAG TEST GEN] [OK] Graph API token obtained")
                    
                    # Resolve site and drive
                    site_data = resolve_sharepoint_site(token, conn['site_url'])
                    site_id = site_data.get('id')
                    drives = list_sharepoint_drives(token, site_id)
                    
                    library_name = conn.get("library_path", "Documents")
                    target_drive = None
                    for drive in drives:
                        if drive.get('name', '').lower() == library_name.lower():
                            target_drive = drive
                            break
                    
                    if not target_drive and drives:
                        target_drive = drives[0]
                    
                    if not target_drive:
                        print(f"[RAG TEST GEN] [ERROR] No document library found")
                        extraction_errors.append({
                            'source': 'sharepoint',
                            'error': 'No document library found'
                        })
                        continue
                    
                    drive_id = target_drive['id']
                    print(f"[RAG TEST GEN] [OK] Using drive: {target_drive.get('name')} (ID: {drive_id})")
                    
                    # STRICT FILTER: Download and extract content from ONLY selected files
                    print(f"\n[STRICT FILTER] Processing {len(selected_file_ids)} selected files...")
                    print(f"[STRICT FILTER] File IDs to process: {selected_file_ids}")
                    
                    for idx, file_id in enumerate(selected_file_ids, 1):
                        # Skip if already processed (prevent duplicates)
                        if file_id in processed_file_ids:
                            print(f"[STRICT FILTER] [{idx}/{len(selected_file_ids)}] [SKIP] Skipping duplicate: {file_id}")
                            continue
                        
                        try:
                            print(f"\n[STRICT FILTER] [{idx}/{len(selected_file_ids)}] Processing file ID: {file_id}")
                            
                            # Get file metadata
                            file_url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{file_id}"
                            file_metadata = graph_api_get(token, file_url)
                            
                            if not file_metadata:
                                print(f"[STRICT FILTER] [ERROR] File metadata not found: {file_id}")
                                extraction_errors.append({
                                    'file': file_id,
                                    'error': 'File metadata not found'
                                })
                                continue
                            
                            # STRICT FILTER: Skip folders (should only process files)
                            if 'folder' in file_metadata:
                                print(f"[STRICT FILTER] [SKIP] Skipping folder: {file_id}")
                                continue
                            
                            file_name = file_metadata.get('name', 'Unknown')
                            file_size = file_metadata.get('size', 0)
                            
                            print(f"[STRICT FILTER] [FILE] File: {file_name}")
                            print(f"[STRICT FILTER] [STATS] Size: {file_size} bytes ({file_size / 1024:.1f} KB)")
                            print(f"[STRICT FILTER] 📥 Downloading content...")
                            
                            # Download file content
                            download_url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{file_id}/content"
                            
                            import requests
                            response = requests.get(
                                download_url,
                                headers={'Authorization': f'Bearer {token}'}
                            )
                            
                            if response.status_code == 200:
                                file_bytes = response.content
                                processed_file_ids.add(file_id)  # Mark as processed
                                
                                print(f"[STRICT FILTER] [OK] Downloaded: {len(file_bytes)} bytes")
                                print(f"[STRICT FILTER] 🔍 Extracting content...")
                                
                                # 🔧 FIX: Strip folder path to prevent folder metadata leakage
                                # Only use file name, not full SharePoint path with folders
                                original_path = file_metadata.get('parentReference', {}).get('path', '')
                                
                                # Extract content using FileContentExtractor
                                file_data = {
                                    'id': file_id,
                                    'name': file_name,
                                    'path': file_name,  # ✅ Use ONLY file name, no folder path
                                    'size': f"{file_size / 1024:.1f} KB" if file_size > 0 else "0 KB",
                                    'last_modified': file_metadata.get('lastModifiedDateTime', '')[:10],
                                    '_original_path': original_path  # Keep original for debugging
                                }
                                
                                print(f"[STRICT FILTER] [SECURITY] Stripped folder path: '{original_path}' -> '{file_name}'")
                                
                                extracted = file_extractor.extract_content(file_data, file_bytes)
                                all_extracted_contents.append(extracted)
                                
                                if extracted.get('extraction_success'):
                                    print(f"[STRICT FILTER] [OK] Extraction successful: {file_name}")
                                    print(f"[STRICT FILTER]    File type: {extracted.get('file_type')}")
                                    print(f"[STRICT FILTER]    Content length: {len(str(extracted.get('content', '')))} chars")
                                else:
                                    print(f"[STRICT FILTER] [ERROR] Extraction failed: {file_name}")
                                    print(f"[STRICT FILTER]    Error: {extracted.get('extraction_error')}")
                                    extraction_errors.append({
                                        'file': file_name,
                                        'error': extracted.get('extraction_error')
                                    })
                            else:
                                print(f"[STRICT FILTER] [ERROR] Download failed: {file_name}")
                                print(f"[STRICT FILTER]    HTTP Status: {response.status_code}")
                                extraction_errors.append({
                                    'file': file_name,
                                    'error': f'Download failed: HTTP {response.status_code}'
                                })
                        
                        except Exception as e:
                            print(f"[STRICT FILTER] [ERROR] Error processing file {file_id}: {type(e).__name__}: {str(e)}")
                            extraction_errors.append({
                                'file': file_id,
                                'error': str(e)
                            })
                    
                    print(f"\n[STRICT FILTER] File processing complete")
                    print(f"[STRICT FILTER] Files processed: {len(processed_file_ids)}/{len(selected_file_ids)}")
                    print(f"[STRICT FILTER] Successful extractions: {sum(1 for e in all_extracted_contents if e.get('extraction_success'))}")
                    print(f"[STRICT FILTER] Failed extractions: {len(extraction_errors)}")
                
                except Exception as e:
                    print(f"[RAG TEST GEN] [ERROR] SharePoint processing error: {type(e).__name__}: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    extraction_errors.append({
                        'source': 'sharepoint',
                        'error': str(e)
                    })
        
        print(f"\n{'='*80}")
        print(f"[STATS] EXTRACTION SUMMARY")
        print(f"{'='*80}")
        print(f"[EXTRACTION] Total files processed: {len(all_extracted_contents)}")
        print(f"[EXTRACTION] Successful extractions: {sum(1 for e in all_extracted_contents if e.get('extraction_success'))}")
        print(f"[EXTRACTION] Failed extractions: {len(extraction_errors)}")
        
        if extraction_errors:
            print(f"\n[EXTRACTION] Errors encountered:")
            for err in extraction_errors[:5]:  # Show first 5 errors
                print(f"  [ERROR] {err.get('file', 'Unknown')}: {err.get('error', 'Unknown error')}")
        
        # STRICT VERIFICATION: Ensure we have content to work with
        successful_extractions = [e for e in all_extracted_contents if e.get('extraction_success')]
        if not successful_extractions:
            print(f"\n[ERROR] STRICT FILTER FAILURE: No content could be extracted from selected files")
            return {
                "success": False,
                "message": "[WARNING] No file content could be extracted. Please check file formats and try again.",
                "errors": extraction_errors,
                "test_cases": [],
                "files_processed": len(all_extracted_contents),
                "successful_extractions": 0
            }
        
        print(f"\n{'='*80}")
        print(f"🤖 RAG TEST GENERATION")
        print(f"{'='*80}")
        print(f"[RAG GENERATION] Generating tests from {len(successful_extractions)} successful extractions...")
        print(f"[RAG GENERATION] Test type IDs: {test_types}")
        print(f"[RAG GENERATION] Mode: {generation_mode}")
        
        # Log category names for better visibility
        if test_types:
            from rag_test_generator import RAGTestGenerator
            category_names = []
            for cat_id in test_types:
                if cat_id in RAGTestGenerator.CATEGORY_MAPPING:
                    category_names.append(RAGTestGenerator.CATEGORY_MAPPING[cat_id]['name'])
            if category_names:
                print(f"[RAG GENERATION] Selected categories:")
                for cat_name in category_names:
                    print(f"  - {cat_name}")
        
        # Generate RAG-based tests from extracted content
        rag_tests = generate_rag_tests(
            successful_extractions,  # Use only successful extractions
            test_types,
            generation_mode,
            custom_parameters
        )
        
        print(f"\n[RAG GENERATION] [OK] Generated {len(rag_tests)} RAG-based test cases")
        
        # STRICT VERIFICATION: Log which files contributed to tests
        source_files = set()
        for test in rag_tests:
            if test.get('source_file'):
                source_files.add(test['source_file'])
        
        print(f"[RAG GENERATION] Tests generated from {len(source_files)} unique files:")
        for source_file in sorted(source_files):
            test_count = sum(1 for t in rag_tests if t.get('source_file') == source_file)
            print(f"  [FILE] {source_file}: {test_count} tests")
        
        # Prepare summary
        summary = {
            'total_tests': len(rag_tests),
            'files_processed': len(all_extracted_contents),
            'successful_extractions': len(successful_extractions),
            'files_selected': len(selected_file_ids),
            'files_contributed_to_tests': len(source_files),
            'by_category': {},
            'by_test_type': {},
            'by_file_type': {},
            'generation_mode': generation_mode,
            'strict_selection_mode': strict_selection_mode,
            'extraction_errors': extraction_errors if extraction_errors else None
        }
        
        for test in rag_tests:
            category = test.get('category', 'Unknown')
            test_type = test.get('test_type', 'Unknown')
            file_type = test.get('file_type', 'unknown')
            
            summary['by_category'][category] = summary['by_category'].get(category, 0) + 1
            summary['by_test_type'][test_type] = summary['by_test_type'].get(test_type, 0) + 1
            summary['by_file_type'][file_type] = summary['by_file_type'].get(file_type, 0) + 1
        
        print(f"\n{'='*80}")
        print(f"[OK] RAG TEST GENERATION COMPLETE")
        print(f"{'='*80}")
        print(f"[SUMMARY] Total tests: {len(rag_tests)}")
        print(f"[SUMMARY] By category: {summary['by_category']}")
        print(f"[SUMMARY] By test type: {summary['by_test_type']}")
        print(f"[SUMMARY] By file type: {summary['by_file_type']}")
        print(f"{'='*80}\n")
        
        return {
            'success': True,
            'generated': len(rag_tests),
            'test_cases': rag_tests,
            'summary': summary,
            'message': f'[OK] Successfully generated {len(rag_tests)} RAG-based test cases from {len(successful_extractions)} files (strict selection mode)',
            'timestamp': datetime.now().isoformat(),
            'generation_method': 'rag_content_aware_strict_selection'
        }
    
    except Exception as e:
        print(f"[RAG TEST GEN] Error: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'message': f'Error generating RAG tests: {str(e)}',
            'test_cases': [],
            'timestamp': datetime.now().isoformat()
        }

@app.get("/api/sharepoint/files")
async def get_sharepoint_files_endpoint(connection_name: str = "sharepoint"):
    """
    Get files from configured SharePoint connection
    """
    try:
        if connection_name not in sharepoint_connections:
            raise HTTPException(
                status_code=404,
                detail="SharePoint connection not configured. Please configure SharePoint first using /api/sharepoint/configure endpoint."
            )
        
        conn = sharepoint_connections[connection_name]
        print(f"[SharePoint Files] Fetching files from: {conn['site_url']}")
        print(f"[SharePoint Files] Library: {conn.get('library_path', 'Shared Documents')}")
        print(f"[SharePoint Files] Auth method: {conn.get('auth_method', 'unknown')}")
        
        # Import required libraries
        from office365.sharepoint.client_context import ClientContext
        
        # Use Microsoft Graph API to fetch files
        if conn.get('tenant_id') and conn.get('client_id') and conn.get('client_secret'):
            print(f"[SharePoint Files] Using Microsoft Graph API")
            
            try:
                # Get Graph API token
                token = get_sharepoint_graph_token(
                    conn['tenant_id'], 
                    conn['client_id'], 
                    conn['client_secret']
                )
                
                # Resolve site
                site_data = resolve_sharepoint_site(token, conn['site_url'])
                site_id = site_data.get('id')
                
                # List drives (document libraries)
                drives = list_sharepoint_drives(token, site_id)
                
                # Find the requested library
                library_name = conn.get("library_path", "Documents")
                target_drive = None
                for drive in drives:
                    if drive.get('name', '').lower() == library_name.lower():
                        target_drive = drive
                        break
                
                # If not found, use first library
                if not target_drive and drives:
                    target_drive = drives[0]
                    library_name = target_drive.get('name', 'Documents')
                
                if not target_drive:
                    return {
                        "status": "error",
                        "message": "No document libraries found",
                        "source_id": connection_name,
                        "data": []
                    }
                
                # Fetch files from the library
                items = list_sharepoint_files(token, target_drive['id'], max_files=20)
                
                print(f"[SharePoint Files] Retrieved {len(items)} items from '{library_name}'")
                
                # Transform to file format for UI
                files = []
                for item in items:
                    # Skip folders
                    if 'folder' in item:
                        continue
                    
                    file_name = item.get("name", "Unknown")
                    file_size = item.get("size", 0)
                    modified = (item.get("lastModifiedDateTime", ""))[:10]
                    
                    # Format file size
                    size_formatted = "N/A"
                    if file_size:
                        size_kb = file_size / 1024
                        if size_kb < 1024:
                            size_formatted = f"{size_kb:.1f} KB"
                        else:
                            size_formatted = f"{(size_kb/1024):.1f} MB"
                    
                    files.append({
                        "id": item.get("id", f"sp-{len(files)}"),
                        "name": file_name,
                        "type": "document",
                        "path": f"/{library_name}/{file_name}",
                        "size": size_formatted,
                        "last_modified": modified
                    })
                
                print(f"[SharePoint Files] Processed {len(files)} files successfully")
                
                return {
                    "status": "success",
                    "source_id": "sharepoint",
                    "data_source": f"SharePoint - {conn['site_url']}",
                    "library": library_name,
                    "total": len(files),
                    "data": files,
                    "configured_at": conn.get('configured_at'),
                    "timestamp": datetime.now().isoformat()
                }
                
            except Exception as graph_error:
                error_str = str(graph_error)
                print(f"[SharePoint Files ERROR] {error_str}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Error fetching SharePoint files: {error_str}"
                )
        else:
            raise HTTPException(
                status_code=400,
                detail="No SharePoint credentials configured"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        error_type = type(e).__name__
        raise HTTPException(
            status_code=500, 
            detail=f"Error retrieving SharePoint files: {error_type}: {str(e)}"
        )

# ============================================
# DIRECT JIRA API INTEGRATION
# ============================================

class JiraDirectConfig(BaseModel):
    """Configuration for direct Jira API connection"""
    jira_url: str
    email: str
    api_token: str
    connection_name: str = "jira_direct"

@app.post("/api/jira/test-connection")
async def test_jira_direct_connection(config: JiraDirectConfig):
    """
    Test direct connection to Jira API and automatically configure on success
    """
    try:
        from jira_direct_connector import JiraConnector
        
        connector = JiraConnector(
            jira_url=config.jira_url,
            email=config.email,
            api_token=config.api_token
        )
        
        result = connector.test_connection()
        result["jira_url"] = config.jira_url
        result["connection_type"] = "Direct Jira API"
        
        # 🔥 AUTO-CONFIGURE: Save connection on successful test
        if result.get("status") == "success":
            print(f"[Jira] ✅ Test successful - Auto-configuring connection...")
            
            jira_direct_connections[config.connection_name] = connector
            
            # Mark as configured in source_configurations
            source_configurations["jira"] = {
                'config': {
                    'jira_url': config.jira_url,
                    'email': config.email,
                    'api_token': config.api_token,
                    'connection_type': 'direct_api'
                },
                'configured_at': datetime.now().isoformat(),
                'status': 'connected'
            }
            
            # Save to file
            save_configurations()
            
            result["auto_configured"] = True
            result["message"] = "✅ Jira connection tested and configured successfully"
            print(f"[Jira] ✅ Auto-configuration complete")
            
            # 🔥 FETCH FILES IMMEDIATELY: After successful configuration, fetch issues
            print(f"[Jira] 📂 Fetching issues from configured source...")
            try:
                files_response = await get_source_files("jira")
                if files_response and 'data' in files_response:
                    result["files"] = files_response.get('data', [])
                    result["total_files"] = files_response.get('total', 0)
                    print(f"[Jira] ✅ Fetched {len(result['files'])} issues")
                else:
                    result["files"] = []
                    result["total_files"] = 0
                    print(f"[Jira] ⚠️ No issues returned")
            except Exception as file_error:
                print(f"[Jira] ⚠️ Could not fetch issues: {file_error}")
                result["files"] = []
                result["total_files"] = 0
                result["files_fetch_error"] = str(file_error)
        
        return result
        
    except ImportError:
        return {
            "status": "error",
            "message": "Jira connector not available",
            "details": "jira_direct_connector.py not found"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": "Connection test failed",
            "details": str(e)
        }

@app.post("/api/jira/configure")
async def configure_jira_direct(config: JiraDirectConfig):
    """
    Configure and save direct Jira connection
    """
    try:
        # Test connection first
        test_result = await test_jira_direct_connection(config)
        
        if test_result.get("status") != "success":
            return test_result
        
        # Save connection
        from jira_direct_connector import JiraConnector
        
        connector = JiraConnector(
            jira_url=config.jira_url,
            email=config.email,
            api_token=config.api_token
        )
        
        jira_direct_connections[config.connection_name] = connector
        
        # Mark as configured in source_configurations
        source_configurations["jira"] = {
            'config': {
                'jira_url': config.jira_url,
                'email': config.email,
                'api_token': config.api_token,  # Store for persistence
                'connection_type': 'direct_api'
            },
            'configured_at': datetime.now().isoformat(),
            'status': 'connected'
        }
        
        # Save configurations to file
        save_configurations()
        
        return {
            "status": "success",
            "message": "Jira direct connection configured successfully",
            "connection_name": config.connection_name,
            "details": test_result
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": "Configuration failed",
            "details": str(e)
        }

@app.get("/api/jira/projects")
async def get_jira_projects(connection_name: str = "jira_direct"):
    """
    Get all Jira projects
    """
    try:
        if connection_name not in jira_direct_connections:
            raise HTTPException(
                status_code=404,
                detail="Jira connection not configured. Please configure first."
            )
        
        connector = jira_direct_connections[connection_name]
        projects = connector.get_projects()
        
        return {
            "status": "success",
            "projects": projects,
            "count": len(projects),
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting projects: {str(e)}")

@app.get("/api/jira/issues")
async def get_jira_issues(
    connection_name: str = "jira_direct",
    project_key: Optional[str] = None,
    max_results: int = 50,
    start_at: int = 0
):
    """
    Get Jira issues with optional project filter
    """
    try:
        if connection_name not in jira_direct_connections:
            raise HTTPException(
                status_code=404,
                detail="Jira connection not configured"
            )
        
        connector = jira_direct_connections[connection_name]
        result = connector.get_issues(
            project_key=project_key,
            max_results=max_results,
            start_at=start_at
        )
        
        if result.get('status') == 'success':
            return {
                "status": "success",
                "issues": result.get('issues', []),
                "total": result.get('total', 0),
                "max_results": result.get('max_results', max_results),
                "start_at": result.get('start_at', start_at),
                "project_key": project_key,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail=result.get('message', 'Failed to fetch issues'))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting issues: {str(e)}")

@app.get("/api/jira/issue/{issue_key}")
async def get_jira_issue(issue_key: str, connection_name: str = "jira_direct"):
    """
    Get a specific Jira issue by key
    """
    try:
        if connection_name not in jira_direct_connections:
            raise HTTPException(
                status_code=404,
                detail="Jira connection not configured"
            )
        
        connector = jira_direct_connections[connection_name]
        issue = connector.get_issue(issue_key)
        
        if issue:
            return {
                "status": "success",
                "issue": issue,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=404, detail=f"Issue {issue_key} not found")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting issue: {str(e)}")

@app.post("/api/jira/search")
async def search_jira_issues_direct(
    query: str = Body(..., embed=True),
    connection_name: str = Body("jira_direct", embed=True),
    max_results: int = Body(20, embed=True)
):
    """
    Search Jira issues by text
    """
    try:
        if connection_name not in jira_direct_connections:
            raise HTTPException(
                status_code=404,
                detail="Jira connection not configured"
            )
        
        connector = jira_direct_connections[connection_name]
        issues = connector.search_issues(query, max_results)
        
        return {
            "status": "success",
            "query": query,
            "issues": issues,
            "count": len(issues),
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.get("/api/jira/my-issues")
async def get_my_jira_issues(
    connection_name: str = "jira_direct",
    max_results: int = 50
):
    """
    Get issues assigned to current user
    """
    try:
        if connection_name not in jira_direct_connections:
            raise HTTPException(
                status_code=404,
                detail="Jira connection not configured"
            )
        
        connector = jira_direct_connections[connection_name]
        issues = connector.get_my_issues(max_results)
        
        return {
            "status": "success",
            "issues": issues,
            "count": len(issues),
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting my issues: {str(e)}")

# ============================================
# GITHUB INTEGRATION
# ============================================

class GitHubConfig(BaseModel):
    """Configuration for GitHub connection"""
    username: str  # GitHub username
    token: str  # Personal Access Token
    repo: str  # Repository (e.g., "owner/repo-name")
    branch: Optional[str] = "main"  # Default branch
    path: Optional[str] = ""  # Path within repo (root if empty)
    connection_name: str = "github"

@app.post("/api/github/test-connection")
async def test_github_connection(config: GitHubConfig):
    """
    Test GitHub connection with username and Personal Access Token (PAT)
    
    Note: GitHub requires a Personal Access Token instead of password.
    Create one at: https://github.com/settings/tokens
    Required scopes: repo, read:org
    """
    try:
        import requests
        
        print(f"[GitHub] Testing connection for {config.username} to {config.repo}")
        
        # Test basic authentication with /user endpoint
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {config.token}",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        
        # Test 1: Verify credentials
        user_response = requests.get("https://api.github.com/user", headers=headers, timeout=10)
        
        if user_response.status_code == 401:
            return {
                "status": "error",
                "error_type": "authentication",
                "message": "Authentication failed - Invalid Personal Access Token",
                "details": "Your GitHub Personal Access Token is invalid or expired.",
                "fix_instructions": [
                    "1. Go to https://github.com/settings/tokens",
                    "2. Generate a new Personal Access Token (classic)",
                    "3. Select scopes: 'repo' (full control of private repositories) and 'read:org' (read organization data)",
                    "4. Copy the token and use it in the configuration",
                    "5. Note: Never use your GitHub password - always use Personal Access Token"
                ]
            }
        
        if user_response.status_code != 200:
            return {
                "status": "error",
                "error_type": "api_error",
                "message": f"GitHub API error: {user_response.status_code}",
                "details": user_response.text
            }
        
        user_data = user_response.json()
        authenticated_user = user_data.get('login', 'Unknown')
        
        print(f"[GitHub] [+] Authenticated as: {authenticated_user}")
        
        # Test 2: Verify repository access
        repo_url = f"https://api.github.com/repos/{config.repo}"
        repo_response = requests.get(repo_url, headers=headers, timeout=10)
        
        if repo_response.status_code == 404:
            return {
                "status": "error",
                "error_type": "not_found",
                "message": f"Repository not found: {config.repo}",
                "details": "The repository doesn't exist or you don't have access to it.",
                "fix_instructions": [
                    f"1. Verify the repository name is correct: {config.repo}",
                    "2. Format should be: owner/repo-name (e.g., 'microsoft/vscode')",
                    "3. Ensure you have at least read access to this repository",
                    "4. For private repos, your PAT must have 'repo' scope"
                ]
            }
        
        if repo_response.status_code == 403:
            # Check if it's rate limiting
            if 'X-RateLimit-Remaining' in repo_response.headers:
                remaining = repo_response.headers.get('X-RateLimit-Remaining', '0')
                if remaining == '0':
                    reset_time = repo_response.headers.get('X-RateLimit-Reset', 'Unknown')
                    return {
                        "status": "error",
                        "error_type": "rate_limit",
                        "message": "GitHub API rate limit exceeded",
                        "details": f"Rate limit will reset at: {reset_time}",
                        "fix_instructions": [
                            "GitHub API rate limits:",
                            "- Authenticated: 5,000 requests per hour",
                            "- Unauthenticated: 60 requests per hour",
                            f"Your limit will reset at: {reset_time}",
                            "Wait for the reset or use a different token"
                        ]
                    }
            
            return {
                "status": "error",
                "error_type": "authorization",
                "message": "Access forbidden to repository",
                "details": "You don't have permission to access this repository.",
                "fix_instructions": [
                    "1. Verify your Personal Access Token has 'repo' scope",
                    "2. For organization repos, you may need 'read:org' scope",
                    "3. Check that you're a collaborator on the repository",
                    "4. Private repos require explicit access granted by the owner"
                ]
            }
        
        if repo_response.status_code != 200:
            return {
                "status": "error",
                "error_type": "api_error",
                "message": f"GitHub API error: {repo_response.status_code}",
                "details": repo_response.text
            }
        
        repo_data = repo_response.json()
        repo_name = repo_data.get('full_name', config.repo)
        is_private = repo_data.get('private', False)
        default_branch = repo_data.get('default_branch', 'main')
        
        print(f"[GitHub] [+] Repository access verified: {repo_name} (private: {is_private})")
        
        # Test 3: Check branch exists
        branch_to_check = config.branch or default_branch
        branch_url = f"https://api.github.com/repos/{config.repo}/branches/{branch_to_check}"
        branch_response = requests.get(branch_url, headers=headers, timeout=10)
        
        if branch_response.status_code == 404:
            return {
                "status": "warning",
                "message": f"Branch '{branch_to_check}' not found",
                "details": f"Will use default branch '{default_branch}' instead",
                "repo_name": repo_name,
                "authenticated_as": authenticated_user,
                "default_branch": default_branch
            }
        
        # All tests passed - AUTO-CONFIGURE
        print(f"[GitHub] ✅ Test successful - Auto-configuring connection...")
        
        # Save connection
        github_connections[config.connection_name] = {
            'username': config.username,
            'token': config.token,
            'repo': config.repo,
            'branch': config.branch or default_branch,
            'path': config.path,
            'configured_at': datetime.now().isoformat()
        }
        
        # Mark as configured in source_configurations
        source_configurations["github"] = {
            'config': {
                'username': config.username,
                'token': config.token,
                'repo': config.repo,
                'branch': config.branch or default_branch,
                'path': config.path,
                'connection_type': 'github_api'
            },
            'configured_at': datetime.now().isoformat(),
            'status': 'connected'
        }
        
        # Save configurations to file
        save_configurations()
        
        print(f"[GitHub] ✅ Auto-configuration complete")
        
        result = {
            "status": "success",
            "message": "✅ GitHub connection tested and configured successfully",
            "authenticated_as": authenticated_user,
            "repo_name": repo_name,
            "repo_type": "private" if is_private else "public",
            "default_branch": default_branch,
            "branch": branch_to_check,
            "path": config.path or "(root)",
            "connection_type": "github_api",
            "auto_configured": True,
            "rate_limit": {
                "remaining": repo_response.headers.get('X-RateLimit-Remaining', 'Unknown'),
                "limit": repo_response.headers.get('X-RateLimit-Limit', 'Unknown'),
                "reset_at": repo_response.headers.get('X-RateLimit-Reset', 'Unknown')
            }
        }
        
        # 🔥 FETCH FILES IMMEDIATELY: After successful configuration, fetch files
        print(f"[GitHub] 📂 Fetching files from configured repository...")
        try:
            files_response = await get_source_files("github")
            if files_response and 'data' in files_response:
                result["files"] = files_response.get('data', [])
                result["total_files"] = files_response.get('total', 0)
                print(f"[GitHub] ✅ Fetched {len(result['files'])} files")
            else:
                result["files"] = []
                result["total_files"] = 0
                print(f"[GitHub] ⚠️ No files returned")
        except Exception as file_error:
            print(f"[GitHub] ⚠️ Could not fetch files: {file_error}")
            result["files"] = []
            result["total_files"] = 0
            result["files_fetch_error"] = str(file_error)
        
        return result
    
    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "error_type": "timeout",
            "message": "Connection timeout",
            "details": "GitHub API did not respond within 10 seconds",
            "fix_instructions": ["Check your internet connection", "Try again in a moment"]
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "error_type": "connection",
            "message": "Cannot connect to GitHub",
            "details": "Network connection error",
            "fix_instructions": ["Check your internet connection", "Verify you can access https://github.com"]
        }
    except Exception as e:
        return {
            "status": "error",
            "error_type": "unknown",
            "message": "Connection test failed",
            "details": str(e)
        }

@app.post("/api/github/configure")
async def configure_github(config: GitHubConfig):
    """
    Configure and save GitHub connection
    """
    try:
        # Test connection first
        test_result = await test_github_connection(config)
        
        if test_result.get("status") not in ["success", "warning"]:
            return test_result
        
        # Save connection
        github_connections[config.connection_name] = {
            'username': config.username,
            'token': config.token,
            'repo': config.repo,
            'branch': config.branch or test_result.get('default_branch', 'main'),
            'path': config.path,
            'configured_at': datetime.now().isoformat()
        }
        
        # Mark as configured in source_configurations
        source_configurations["github"] = {
            'config': {
                'username': config.username,
                'token': config.token,  # Store for persistence
                'repo': config.repo,
                'branch': config.branch,
                'path': config.path,
                'connection_type': 'github_api'
            },
            'configured_at': datetime.now().isoformat(),
            'status': 'connected'
        }
        
        # Save configurations to file
        save_configurations()
        
        return {
            "status": "success",
            "message": "GitHub connection configured successfully",
            "connection_name": config.connection_name,
            "details": test_result
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": "Configuration failed",
            "details": str(e)
        }

@app.get("/api/github/repos")
async def get_github_repos(connection_name: str = "github"):
    """
    Get list of accessible repositories for the authenticated user
    """
    try:
        if connection_name not in github_connections:
            raise HTTPException(
                status_code=404,
                detail="GitHub connection not configured. Please configure first."
            )
        
        import requests
        gh_config = github_connections[connection_name]
        
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {gh_config['token']}",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        
        # Get user's repositories
        response = requests.get("https://api.github.com/user/repos", headers=headers, timeout=10)
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        
        repos = response.json()
        
        return {
            "status": "success",
            "repos": [{"name": r.get("full_name"), "private": r.get("private"), "default_branch": r.get("default_branch")} for r in repos],
            "count": len(repos),
            "timestamp": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting repositories: {str(e)}")

# ============================================
# UNIFIED CONNECTOR ARCHITECTURE
# ============================================

# Import and include unified connector API
try:
    from connector_api import router as connector_router
    from connector_factory import ConnectorFactory
    from base_connector import DataSourceType
    
    # Include connector router
    app.include_router(connector_router)
    
    print("[STARTUP] [OK] Unified Connector API loaded")
    print("   - Management: /api/connectors/*")
    print("   - Health: /api/connectors/health/*")
    print("   - Debug: /api/connectors/compare, /diagnose")
    
    # Initialize global factory
    connector_factory = ConnectorFactory()
    
    # Register connector classes
    try:
        from sharepoint_connector_v2 import SharePointConnectorV2
        connector_factory.register_connector_class(DataSourceType.SHAREPOINT, SharePointConnectorV2)
        print("   - Registered: SharePoint Connector V2")
    except ImportError as e:
        print(f"   - [WARNING]  SharePoint V2 not available: {e}")
    
    try:
        from jira_connector_v2 import JiraConnectorV2
        connector_factory.register_connector_class(DataSourceType.JIRA, JiraConnectorV2)
        print("   - Registered: Jira Connector V2")
    except ImportError as e:
        print(f"   - [WARNING]  Jira V2 not available: {e}")
    
except ImportError as e:
    print(f"[STARTUP] [WARNING]  Unified Connector API not loaded: {e}")
    print("   - Continuing with legacy connectors only")

# ============================================
# ENHANCED DYNAMIC RAG ENDPOINTS
# ============================================

@app.post("/api/tests/generate-dynamic-rag")
async def generate_dynamic_rag_tests(request: Dict[str, Any] = Body(...)):
    """
    Generate tests using enhanced RAG with true dynamic, context-aware generation
    
    This endpoint implements:
    - Context retrieval ONLY from selected files
    - Category-specific generation (only selected categories)
    - Dynamic prompts based on file content
    - LLM-based generation for realistic test cases
    
    Request body:
    {
        "selected_files": [
            {
                "id": "file_id",
                "name": "filename.ext",
                "content": "file content...",
                "type": "document/json/csv/etc"
            }
        ],
        "selected_categories": ["Positive", "Negative", "Edge", "Security", "Performance"],
        "num_tests_per_category": 5
    }
    """
    try:
        from enhanced_rag_generator import EnhancedRAGTestGenerator
        
        selected_files = request.get('selected_files', [])
        selected_categories = request.get('selected_categories', [])
        num_tests = request.get('num_tests_per_category', 5)
        
        # Validation
        if not selected_files:
            raise HTTPException(
                status_code=400,
                detail="No files selected. Please select at least one file to generate tests from."
            )
        
        if not selected_categories:
            raise HTTPException(
                status_code=400,
                detail="No categories selected. Please select at least one test category."
            )
        
        print(f"\n{'='*80}")
        print(f"[DYNAMIC RAG] Enhanced RAG Test Generation Request")
        print(f"{'='*80}")
        print(f"[DYNAMIC RAG] Selected Files: {len(selected_files)}")
        for f in selected_files:
            print(f"[DYNAMIC RAG]   - {f.get('name', 'Unknown')}")
        print(f"[DYNAMIC RAG] Selected Categories: {selected_categories}")
        print(f"[DYNAMIC RAG] Tests per Category: {num_tests}")
        print(f"{'='*80}\n")
        
        # Initialize enhanced generator
        generator = EnhancedRAGTestGenerator(llm_mode='mock')  # Change to 'openai' for real LLM
        
        # Generate tests
        result = generator.generate_tests(
            selected_files=selected_files,
            selected_categories=selected_categories,
            num_tests_per_category=num_tests
        )
        
        print(f"\n[DYNAMIC RAG] ✅ Successfully generated {result['generated']} tests")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error generating dynamic RAG tests: {str(e)}"
        )


@app.post("/api/tests/verify-dynamic-generation")
async def verify_generation_is_dynamic(request: Dict[str, Any] = Body(...)):
    """
    Verification endpoint to test if generation is truly dynamic
    
    This endpoint helps verify that:
    - Different file selections produce different outputs
    - Different category selections produce different test types
    - No cross-contamination between selections
    
    Request body:
    {
        "test_case_1": {
            "files": [...],
            "categories": [...]
        },
        "test_case_2": {
            "files": [...],
            "categories": [...]
        }
    }
    
    Returns comparison and verdict on whether system is dynamic
    """
    try:
        from enhanced_rag_generator import EnhancedRAGTestGenerator, verify_dynamic_generation
        
        tc1 = request.get('test_case_1', {})
        tc2 = request.get('test_case_2', {})
        
        if not tc1 or not tc2:
            raise HTTPException(
                status_code=400,
                detail="Both test_case_1 and test_case_2 are required for comparison"
            )
        
        print(f"\n{'='*80}")
        print(f"[VERIFICATION] Dynamic Generation Verification")
        print(f"{'='*80}")
        print(f"[VERIFICATION] Test Case 1: {len(tc1.get('files', []))} files, {tc1.get('categories', [])}")
        print(f"[VERIFICATION] Test Case 2: {len(tc2.get('files', []))} files, {tc2.get('categories', [])}")
        print(f"{'='*80}\n")
        
        generator = EnhancedRAGTestGenerator(llm_mode='mock')
        
        # Generate both sets
        print("[VERIFICATION] Generating test set 1...")
        result1 = generator.generate_tests(
            selected_files=tc1.get('files', []),
            selected_categories=tc1.get('categories', [])
        )
        
        print("[VERIFICATION] Generating test set 2...")
        result2 = generator.generate_tests(
            selected_files=tc2.get('files', []),
            selected_categories=tc2.get('categories', [])
        )
        
        # Verify they're different
        print("[VERIFICATION] Comparing results...")
        verification = verify_dynamic_generation(
            result1['test_cases'],
            result2['test_cases'],
            tc1,
            tc2
        )
        
        print(f"[VERIFICATION] Verdict: {verification['verdict']}")
        
        return {
            'success': True,
            'test_set_1': result1,
            'test_set_2': result2,
            'verification': verification
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error in verification: {str(e)}"
        )


# ============================================
# VARIANCE TESTING ENDPOINT
# ============================================

class VarianceTestRequest(BaseModel):
    """Request model for variance testing"""
    base_query: str
    retrieved_context: str
    num_variances: int = 5


class DocumentVarianceRequest(BaseModel):
    """Request model for document-based variance testing"""
    document_content: str
    category: str
    num_variances: int = 5


@app.post("/api/tests/variance-testing")
async def variance_testing(request: VarianceTestRequest):
    """
    Execute variance-based testing with 5 query variations
    
    This endpoint:
    1. Generates 5 query variances (Exact, Paraphrased, Short, Ambiguous, Conversational)
    2. Executes each variance independently
    3. Calculates similarity scores
    4. Detects hallucinations
    5. Returns PASS/FAIL results for each variance
    """
    try:
        from services.ollama_client import OllamaClient
        from services.variance_execution_engine import VarianceExecutionEngine
        
        # Initialize components
        ollama_client = OllamaClient()
        variance_engine = VarianceExecutionEngine(ollama_client)
        
        # Execute variance testing
        results = variance_engine.execute_variance_testing(
            base_query=request.base_query,
            retrieved_context=request.retrieved_context,
            num_variances=request.num_variances
        )
        
        return {
            'success': True,
            'data': results
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Variance testing failed: {str(e)}"
        )


@app.post("/api/tests/variance-from-document")
async def variance_from_document(request: DocumentVarianceRequest):
    """
    Execute variance testing starting from document content
    
    This endpoint:
    1. Generates a base query from document content
    2. Creates 5 query variances
    3. Executes and validates each variance
    4. Returns comprehensive testing report
    """
    try:
        from services.ollama_client import OllamaClient
        from services.variance_execution_engine import VarianceExecutionEngine
        
        # Initialize components
        ollama_client = OllamaClient()
        variance_engine = VarianceExecutionEngine(ollama_client)
        
        # Execute variance testing from document
        results = variance_engine.execute_from_document(
            document_content=request.document_content,
            category=request.category,
            num_variances=request.num_variances
        )
        
        return {
            'success': True,
            'data': results
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Document variance testing failed: {str(e)}"
        )


# ============================================
# RUN SERVER
# ============================================

if __name__ == "__main__":
    print("[STARTUP] Starting RAG Test Generator Backend API...")
    print("[ENDPOINTS] Endpoints:")
    print("   - Chatbot: http://localhost:5000/api/chat")
    print("   - Data Retrieval: http://localhost:5000/api/retrieve")
    print("   - Health Check: http://localhost:5000/health")
    print("\n[DOCS] API Documentation: http://localhost:5000/docs")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=5000,
        reload=False,
        log_level="info"
    )
