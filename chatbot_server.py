"""
Standalone Chatbot Server with UI
Runs on port 8001 with data source configuration
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from datetime import datetime
import uvicorn
import os

app = FastAPI(
    title="RAG Chatbot Assistant",
    description="Standalone chatbot with data source configuration",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Check Ollama availability
OLLAMA_AVAILABLE = False
try:
    from services.ollama_client import get_ollama_client
    llm = get_ollama_client()
    if llm:
        OLLAMA_AVAILABLE = True
        print("[✓] Ollama services available")
except Exception as e:
    print(f"[WARNING] Ollama not available: {str(e)}")

# Store active data source configuration
active_data_source = {
    "source_type": "none",
    "source_status": "disconnected",
    "config": {}
}

# Request/Response Models
class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[Dict[str, str]]] = []

class DataSourceConfigRequest(BaseModel):
    source_type: str  # sharepoint, jira, github, azure
    config: Dict[str, Any]

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serve the chatbot UI"""
    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RAG Chatbot Assistant</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: #f7f7f8;
            height: 100vh;
            display: flex;
            overflow: hidden;
        }

        .sidebar {
            width: 280px;
            background: #202123;
            color: white;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 20px;
            overflow-y: auto;
        }

        .sidebar h2 {
            font-size: 16px;
            font-weight: 600;
            margin-bottom: 10px;
        }

        .sidebar-section {
            background: #2d2d30;
            padding: 15px;
            border-radius: 8px;
        }

        .data-source-selector {
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .source-btn {
            padding: 10px;
            background: #343541;
            border: 1px solid #565869;
            border-radius: 6px;
            color: white;
            cursor: pointer;
            font-size: 13px;
            transition: all 0.2s;
        }

        .source-btn:hover {
            background: #40414f;
        }

        .source-btn.active {
            background: #10a37f;
            border-color: #10a37f;
        }

        .config-panel {
            display: none;
            flex-direction: column;
            gap: 10px;
            margin-top: 10px;
        }

        .config-panel.visible {
            display: flex;
        }

        .config-input {
            padding: 8px;
            background: #40414f;
            border: 1px solid #565869;
            border-radius: 4px;
            color: white;
            font-size: 12px;
        }

        .config-input::placeholder {
            color: #8e8ea0;
        }

        .connect-btn {
            padding: 10px;
            background: #10a37f;
            border: none;
            border-radius: 6px;
            color: white;
            cursor: pointer;
            font-weight: 600;
            font-size: 13px;
        }

        .connect-btn:hover {
            background: #0d8c6c;
        }

        .connect-btn:disabled {
            background: #565869;
            cursor: not-allowed;
        }

        .status-indicator {
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px;
            background: #343541;
            border-radius: 6px;
            font-size: 12px;
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #ef4444;
        }

        .status-dot.connected {
            background: #10a37f;
        }

        .main-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: white;
        }

        .header {
            padding: 20px 30px;
            border-bottom: 1px solid #e5e5e5;
            background: white;
        }

        .header h1 {
            font-size: 20px;
            font-weight: 600;
            color: #202123;
        }

        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 30px;
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .message {
            display: flex;
            gap: 15px;
            max-width: 800px;
            animation: fadeIn 0.3s ease-in;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .message.user {
            margin-left: auto;
            flex-direction: row-reverse;
        }

        .avatar {
            width: 36px;
            height: 36px;
            border-radius: 4px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 600;
            flex-shrink: 0;
        }

        .avatar.user {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .avatar.bot {
            background: linear-gradient(135deg, #10a37f 0%, #0d8c6c 100%);
            color: white;
        }

        .message-content {
            background: #f7f7f8;
            padding: 12px 16px;
            border-radius: 12px;
            line-height: 1.6;
            font-size: 14px;
            color: #202123;
        }

        .message.user .message-content {
            background: #10a37f;
            color: white;
        }

        .loading {
            display: flex;
            gap: 6px;
            padding: 16px;
        }

        .loading-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #10a37f;
            animation: bounce 1.4s infinite ease-in-out both;
        }

        .loading-dot:nth-child(1) { animation-delay: -0.32s; }
        .loading-dot:nth-child(2) { animation-delay: -0.16s; }

        @keyframes bounce {
            0%, 80%, 100% { transform: scale(0); }
            40% { transform: scale(1); }
        }

        .input-container {
            padding: 20px 30px;
            border-top: 1px solid #e5e5e5;
            background: white;
        }

        .input-wrapper {
            display: flex;
            gap: 12px;
            max-width: 800px;
            margin: 0 auto;
        }

        .input-box {
            flex: 1;
            padding: 14px 18px;
            border: 1px solid #d9d9e3;
            border-radius: 12px;
            font-size: 14px;
            font-family: inherit;
            resize: none;
            min-height: 50px;
            max-height: 200px;
        }

        .input-box:focus {
            outline: none;
            border-color: #10a37f;
        }

        .send-btn {
            width: 50px;
            height: 50px;
            background: #10a37f;
            border: none;
            border-radius: 12px;
            color: white;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            transition: all 0.2s;
        }

        .send-btn:hover {
            background: #0d8c6c;
        }

        .send-btn:disabled {
            background: #d9d9e3;
            cursor: not-allowed;
        }

        .welcome-screen {
            flex: 1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 40px;
            text-align: center;
            gap: 30px;
        }

        .welcome-screen h2 {
            font-size: 32px;
            color: #202123;
        }

        .welcome-screen p {
            font-size: 16px;
            color: #6e6e80;
            max-width: 500px;
        }

        .suggestions {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 12px;
            max-width: 800px;
            width: 100%;
        }

        .suggestion-card {
            padding: 16px;
            background: #f7f7f8;
            border: 1px solid #e5e5e5;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.2s;
            text-align: left;
        }

        .suggestion-card:hover {
            background: #ececf1;
            border-color: #10a37f;
        }

        .suggestion-card strong {
            display: block;
            margin-bottom: 6px;
            color: #202123;
            font-size: 13px;
        }

        .suggestion-card span {
            font-size: 12px;
            color: #6e6e80;
        }
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-section">
            <h2>🔌 Data Sources</h2>
            <div class="data-source-selector">
                <button class="source-btn" data-source="sharepoint">📂 SharePoint</button>
                <button class="source-btn" data-source="jira">🔍 Jira</button>
                <button class="source-btn" data-source="github">📦 GitHub</button>
                <button class="source-btn" data-source="azure">🔷 Azure DevOps</button>
            </div>
        </div>

        <div id="sharepointConfig" class="config-panel">
            <h2>SharePoint Config</h2>
            <input type="text" class="config-input" id="sp-url" placeholder="Site URL">
            <input type="text" class="config-input" id="sp-tenant" placeholder="Tenant ID">
            <input type="text" class="config-input" id="sp-client" placeholder="Client ID">
            <input type="password" class="config-input" id="sp-secret" placeholder="Client Secret">
            <button class="connect-btn" onclick="connectSharePoint()">Connect</button>
        </div>

        <div id="jiraConfig" class="config-panel">
            <h2>Jira Config</h2>
            <input type="text" class="config-input" id="jira-url" placeholder="Jira URL">
            <input type="text" class="config-input" id="jira-email" placeholder="Email">
            <input type="password" class="config-input" id="jira-token" placeholder="API Token">
            <button class="connect-btn" onclick="connectJira()">Connect</button>
        </div>

        <div id="githubConfig" class="config-panel">
            <h2>GitHub Config</h2>
            <input type="text" class="config-input" id="gh-repo" placeholder="Repository (owner/repo)">
            <input type="text" class="config-input" id="gh-branch" placeholder="Branch (main)">
            <input type="password" class="config-input" id="gh-token" placeholder="Personal Access Token">
            <button class="connect-btn" onclick="connectGitHub()">Connect</button>
        </div>

        <div id="azureConfig" class="config-panel">
            <h2>Azure DevOps Config</h2>
            <input type="text" class="config-input" id="az-org" placeholder="Organization">
            <input type="text" class="config-input" id="az-project" placeholder="Project">
            <input type="password" class="config-input" id="az-pat" placeholder="Personal Access Token">
            <button class="connect-btn" onclick="connectAzure()">Connect</button>
        </div>

        <div class="sidebar-section">
            <h2>📊 Connection Status</h2>
            <div class="status-indicator">
                <span class="status-dot" id="statusDot"></span>
                <span id="statusText">Not Connected</span>
            </div>
        </div>
    </div>

    <div class="main-content">
        <div class="header">
            <h1>🤖 RAG Chatbot Assistant</h1>
        </div>

        <div class="chat-container" id="chatContainer">
            <div class="welcome-screen" id="welcomeScreen">
                <h2>Welcome to RAG Chatbot Assistant</h2>
                <p>Connect a data source from the sidebar, then ask me anything about your testing, data, or analysis needs.</p>
                <div class="suggestions">
                    <div class="suggestion-card" onclick="sendSuggestion('Analyze my test results')">
                        <strong>📊 Analysis</strong>
                        <span>Analyze test results</span>
                    </div>
                    <div class="suggestion-card" onclick="sendSuggestion('Explain test failures')">
                        <strong>🔍 Debug</strong>
                        <span>Debug test failures</span>
                    </div>
                    <div class="suggestion-card" onclick="sendSuggestion('Best practices for testing')">
                        <strong>💡 Guidance</strong>
                        <span>Testing best practices</span>
                    </div>
                    <div class="suggestion-card" onclick="sendSuggestion('Suggest improvements')">
                        <strong>🚀 Improve</strong>
                        <span>Optimization suggestions</span>
                    </div>
                </div>
            </div>
        </div>

        <div class="input-container">
            <div class="input-wrapper">
                <textarea 
                    class="input-box" 
                    id="messageInput" 
                    placeholder="Ask me anything..."
                    rows="1"
                    onkeydown="handleKeyPress(event)"
                ></textarea>
                <button class="send-btn" id="sendBtn" onclick="sendMessage()">
                    ➤
                </button>
            </div>
        </div>
    </div>

    <script>
        let conversationHistory = [];
        let isLoading = false;

        // Data source selection
        document.querySelectorAll('.source-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const source = btn.dataset.source;
                document.querySelectorAll('.source-btn').forEach(b => b.classList.remove('active'));
                document.querySelectorAll('.config-panel').forEach(p => p.classList.remove('visible'));
                btn.classList.add('active');
                document.getElementById(source + 'Config').classList.add('visible');
            });
        });

        // Auto-resize textarea
        document.getElementById('messageInput').addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 200) + 'px';
        });

        function handleKeyPress(event) {
            if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
            }
        }

        function sendSuggestion(text) {
            document.getElementById('messageInput').value = text;
            sendMessage();
        }

        async function sendMessage() {
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (!message || isLoading) return;
            
            // Hide welcome screen
            document.getElementById('welcomeScreen').style.display = 'none';
            
            // Add user message
            addMessage(message, 'user');
            input.value = '';
            input.style.height = 'auto';
            
            // Show loading
            isLoading = true;
            document.getElementById('sendBtn').disabled = true;
            addLoadingIndicator();
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        message: message,
                        conversation_history: conversationHistory
                    })
                });
                
                const data = await response.json();
                removeLoadingIndicator();
                
                if (data.success) {
                    addMessage(data.response, 'bot');
                    conversationHistory.push(
                        { role: 'user', content: message },
                        { role: 'assistant', content: data.response }
                    );
                } else {
                    addMessage('Sorry, I encountered an error: ' + (data.error || 'Unknown error'), 'bot');
                }
            } catch (error) {
                removeLoadingIndicator();
                addMessage('Sorry, I could not connect to the server. Please ensure the backend is running.', 'bot');
            }
            
            isLoading = false;
            document.getElementById('sendBtn').disabled = false;
        }

        function addMessage(content, type) {
            const container = document.getElementById('chatContainer');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            
            const avatar = document.createElement('div');
            avatar.className = `avatar ${type}`;
            avatar.textContent = type === 'user' ? 'U' : '🤖';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            contentDiv.textContent = content;
            
            messageDiv.appendChild(avatar);
            messageDiv.appendChild(contentDiv);
            container.appendChild(messageDiv);
            
            container.scrollTop = container.scrollHeight;
        }

        function addLoadingIndicator() {
            const container = document.getElementById('chatContainer');
            const loadingDiv = document.createElement('div');
            loadingDiv.className = 'message bot';
            loadingDiv.id = 'loadingIndicator';
            
            const avatar = document.createElement('div');
            avatar.className = 'avatar bot';
            avatar.textContent = '🤖';
            
            const loadingContent = document.createElement('div');
            loadingContent.className = 'message-content loading';
            loadingContent.innerHTML = '<div class="loading-dot"></div><div class="loading-dot"></div><div class="loading-dot"></div>';
            
            loadingDiv.appendChild(avatar);
            loadingDiv.appendChild(loadingContent);
            container.appendChild(loadingDiv);
            
            container.scrollTop = container.scrollHeight;
        }

        function removeLoadingIndicator() {
            const loading = document.getElementById('loadingIndicator');
            if (loading) loading.remove();
        }

        function updateStatus(connected, text) {
            const dot = document.getElementById('statusDot');
            const statusText = document.getElementById('statusText');
            
            if (connected) {
                dot.classList.add('connected');
                statusText.textContent = text;
            } else {
                dot.classList.remove('connected');
                statusText.textContent = text;
            }
        }

        async function connectSharePoint() {
            const config = {
                source_type: 'sharepoint',
                config: {
                    site_url: document.getElementById('sp-url').value,
                    tenant_id: document.getElementById('sp-tenant').value,
                    client_id: document.getElementById('sp-client').value,
                    client_secret: document.getElementById('sp-secret').value
                }
            };
            
            try {
                const response = await fetch('/api/configure-source', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(config)
                });
                
                const data = await response.json();
                if (data.success) {
                    updateStatus(true, 'SharePoint Connected');
                    alert('SharePoint connected successfully!');
                } else {
                    alert('Connection failed: ' + data.message);
                }
            } catch (error) {
                alert('Connection error: ' + error.message);
            }
        }

        async function connectJira() {
            const config = {
                source_type: 'jira',
                config: {
                    jira_url: document.getElementById('jira-url').value,
                    email: document.getElementById('jira-email').value,
                    api_token: document.getElementById('jira-token').value
                }
            };
            
            try {
                const response = await fetch('/api/configure-source', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(config)
                });
                
                const data = await response.json();
                if (data.success) {
                    updateStatus(true, 'Jira Connected');
                    alert('Jira connected successfully!');
                } else {
                    alert('Connection failed: ' + data.message);
                }
            } catch (error) {
                alert('Connection error: ' + error.message);
            }
        }

        async function connectGitHub() {
            const config = {
                source_type: 'github',
                config: {
                    repo: document.getElementById('gh-repo').value,
                    branch: document.getElementById('gh-branch').value || 'main',
                    token: document.getElementById('gh-token').value
                }
            };
            
            try {
                const response = await fetch('/api/configure-source', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(config)
                });
                
                const data = await response.json();
                if (data.success) {
                    updateStatus(true, 'GitHub Connected');
                    alert('GitHub connected successfully!');
                } else {
                    alert('Connection failed: ' + data.message);
                }
            } catch (error) {
                alert('Connection error: ' + error.message);
            }
        }

        async function connectAzure() {
            const config = {
                source_type: 'azure',
                config: {
                    organization: document.getElementById('az-org').value,
                    project: document.getElementById('az-project').value,
                    pat: document.getElementById('az-pat').value
                }
            };
            
            try {
                const response = await fetch('/api/configure-source', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(config)
                });
                
                const data = await response.json();
                if (data.success) {
                    updateStatus(true, 'Azure DevOps Connected');
                    alert('Azure DevOps connected successfully!');
                } else {
                    alert('Connection failed: ' + data.message);
                }
            } catch (error) {
                alert('Connection error: ' + error.message);
            }
        }

        // Check server health and data source status on page load
        async function initializeStatus() {
            try {
                // Check health endpoint
                const healthResponse = await fetch('/health');
                const healthData = await healthResponse.json();
                
                if (healthData.status === 'healthy') {
                    // Check if a data source is configured
                    if (healthData.data_source && healthData.data_source !== 'none') {
                        const sourceType = healthData.data_source.charAt(0).toUpperCase() + healthData.data_source.slice(1);
                        updateStatus(true, `Connected - ${sourceType}`);
                    } else if (healthData.ollama_available) {
                        updateStatus(true, 'Ready (No Data Source)');
                    } else {
                        updateStatus(false, 'Ollama Unavailable');
                    }
                } else {
                    updateStatus(false, 'Server Error');
                }
            } catch (error) {
                console.error('Failed to check server status:', error);
                updateStatus(false, 'Connection Failed');
            }
        }

        // Initialize status when page loads
        window.addEventListener('DOMContentLoaded', initializeStatus);
    </script>
</body>
</html>
"""
    return HTMLResponse(content=html_content)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "ollama_available": OLLAMA_AVAILABLE,
        "timestamp": datetime.now().isoformat(),
        "service": "chatbot_assistant",
        "port": 5001,
        "data_source": active_data_source["source_type"]
    }

@app.post("/api/configure-source")
async def configure_source(request: DataSourceConfigRequest):
    """Configure data source connection"""
    global active_data_source
    
    try:
        active_data_source = {
            "source_type": request.source_type,
            "source_status": "connected",
            "config": request.config
        }
        
        return {
            "success": True,
            "message": f"{request.source_type.title()} configured successfully",
            "source_type": request.source_type
        }
    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Chat endpoint"""
    if not OLLAMA_AVAILABLE:
        return {
            "success": False,
            "error": "Ollama not available",
            "response": "AI service is currently unavailable. Please ensure Ollama is running."
        }
    
    try:
        from services.ollama_client import get_ollama_client
        
        # Build context with data source info
        data_source_context = ""
        if active_data_source["source_status"] == "connected":
            source_type = active_data_source["source_type"]
            data_source_context = f"\n\n📚 **Connected Data Source:** {source_type.upper()}\n"
        
        # Build conversation context
        conversation_context = ""
        if request.conversation_history:
            for msg in request.conversation_history[-5:]:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                conversation_context += f"\n{role.upper()}: {content}\n"
        
        # System prompt
        system_prompt = """You are a helpful RAG testing assistant. You help users:
1. Analyze test results and identify patterns
2. Debug test failures and suggest fixes
3. Answer questions about testing best practices
4. Provide insights from connected data sources

Be concise, technical, and actionable in your responses."""
        
        user_prompt = f"""{system_prompt}

{data_source_context}

{conversation_context}

**User Question:**
{request.message}

**Your Response:**"""
        
        # Generate response
        llm = get_ollama_client("phi3")
        response = llm.generate(user_prompt, temperature=0.7, timeout=120)
        
        return {
            "success": True,
            "response": response,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        print(f"[CHAT ERROR] {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "response": "I encountered an error processing your request. Please try again."
        }

@app.get("/api/data-source")
async def get_data_source():
    """Get current data source configuration"""
    return {
        "success": True,
        "data_source": active_data_source
    }

if __name__ == "__main__":
    print("=" * 60)
    print("🤖 RAG CHATBOT ASSISTANT SERVER")
    print("=" * 60)
    print("\n[STARTUP] Starting Chatbot Service...")
    print(f"[OLLAMA] Available: {OLLAMA_AVAILABLE}")
    print("\n[ACCESS]")
    print("   - Chatbot UI: http://localhost:8001")
    print("   - API Docs: http://localhost:5001/docs")
    print("   - Health Check: http://localhost:5001/health")
    print("\n[INFO] Starting server on port 5001...")
    print("=" * 60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=5001,
        log_level="info"
    )
