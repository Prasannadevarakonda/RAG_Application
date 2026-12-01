# External Chatbot Integration Guide

## Overview

The RAG Test Generator now supports connecting to external chatbot APIs, giving you flexibility to use different AI backends or standalone chatbot services.

## Available Chatbot Options

### 1. **Main Backend (Default)** 
- **URL:** `http://localhost:8000`
- **Description:** Built-in chatbot in the main RAG backend
- **Features:** Integrated with test execution, data sources, and full RAG functionality
- **Use When:** You want the chatbot to have full context of your tests and executions

### 2. **Standalone Chatbot UI**
- **URL:** `http://localhost:8001`  
- **Description:** Dedicated chatbot server with its own UI
- **Features:** 
  - Clean ChatGPT-like interface
  - Independent data source configuration
  - Can connect to SharePoint, Jira, GitHub, Azure DevOps
  - Own conversation history
- **Use When:** You want a separate, focused chat experience

### 3. **Custom External API**
- **URL:** Your custom endpoint
- **Description:** Connect to any external chatbot API
- **Features:** Full flexibility to use your own AI services
- **Use When:** You have your own chatbot service or want to use external AI APIs

## How to Configure

### In the Main Application (localhost:3000)

1. **Go to Data Sources** page
2. **Find "Chatbot Assistant" section**
3. **Click "⚙️ Chatbot Settings"** to expand configuration
4. **Enter your chatbot API endpoint:**
   - For main backend: `http://localhost:8000`
   - For standalone chatbot: `http://localhost:8001`
   - For custom API: `http://your-api-url:port`
5. **Click "Test Connection"** to verify
6. **Click "🤖 Open Assistant"** to start chatting

## Starting Different Chatbot Services

### Main Backend (Port 8000)
```bash
.venv\Scripts\python.exe backend_server.py
```

### Standalone Chatbot (Port 8001)
```bash
.\start_chatbot.bat
```
or
```bash
.venv\Scripts\python.exe chatbot_server.py
```

### Both Services Together
Start both backend and chatbot:
```bash
# Terminal 1 - Main Backend
.venv\Scripts\python.exe backend_server.py

# Terminal 2 - Standalone Chatbot  
.\start_chatbot.bat
```

## API Endpoint Requirements

For custom external chatbot APIs, your endpoint must support:

### Health Check Endpoint
```
GET /health
```
**Response:**
```json
{
  "status": "healthy",
  "ollama_available": true,
  "timestamp": "2026-05-14T12:00:00"
}
```

### Chat Endpoint
```
POST /api/verification-chat
```
**Request Body:**
```json
{
  "message": "User's question",
  "conversation_history": [
    {"role": "user", "content": "previous question"},
    {"role": "assistant", "content": "previous answer"}
  ],
  "execution_results": [],
  "data_source": {
    "source_type": "sharepoint",
    "source_status": "connected",
    "config": {}
  }
}
```

**Response:**
```json
{
  "success": true,
  "response": "AI assistant's response",
  "timestamp": "2026-05-14T12:00:00"
}
```

## Use Cases

### Scenario 1: Integrated Testing Workflow
**Use:** Main Backend (port 8000)
- Generate tests
- Execute validation  
- Chat with AI about results
- All in one place

### Scenario 2: Dedicated Chat Experience
**Use:** Standalone Chatbot (port 8001)
- Configure your own data sources
- Clean, focused chat interface
- No test execution clutter
- Great for Q&A and exploration

### Scenario 3: Custom AI Integration
**Use:** External API
- Use OpenAI, Anthropic, or custom models
- Integrate with your existing AI infrastructure
- Full control over prompts and responses

## Troubleshooting

### Connection Failed
1. Verify the service is running on the configured port
2. Check the URL format (include `http://` or `https://`)
3. Ensure no firewall is blocking the connection
4. Try the "Test Connection" button

### Chatbot Not Responding
1. Check the terminal output for errors
2. Verify Ollama is running (if using local AI)
3. Check the API endpoint supports the required format
4. Review browser console for error messages

### Switching Between Chatbots
1. Update the endpoint URL in Chatbot Settings
2. Click "Test Connection"
3. Wait for "✅ Connected" status
4. Open the assistant and start chatting

## Architecture

```
┌─────────────────────────────────────┐
│  Frontend (localhost:3000)          │
│  ┌───────────────────────────────┐  │
│  │  Chatbot Settings             │  │
│  │  [Enter API URL]              │  │
│  └───────────────────────────────┘  │
└──────────────┬──────────────────────┘
               │
               ├──────────────┐
               │              │
               ▼              ▼
┌──────────────────┐  ┌────────────────────┐
│ Main Backend     │  │ Standalone Chatbot │
│ (Port 8000)      │  │ (Port 8001)        │
│                  │  │                    │
│ • Test Gen       │  │ • ChatGPT UI       │
│ • Execution      │  │ • Data Sources     │
│ • RAG Engine     │  │ • Independent      │
│ • Chatbot API    │  │ • Own Config       │
└──────────────────┘  └────────────────────┘
        │                      │
        └──────────┬───────────┘
                   ▼
          ┌────────────────┐
          │  Ollama / AI   │
          │  (Port 11434)  │
          └────────────────┘
```

## Quick Reference

| Feature | Main Backend | Standalone Chatbot | Custom API |
|---------|-------------|-------------------|------------|
| Port | 8000 | 8001 | Your choice |
| UI Integration | Sidebar | Separate page | Sidebar |
| Data Source Config | Shared | Independent | External |
| Test Context | Full access | Via API | Via API |
| Setup Complexity | Low | Low | Medium-High |

## Support

For issues or questions:
1. Check service is running: `http://localhost:PORT/health`
2. Review terminal output for errors
3. Check API documentation: `http://localhost:PORT/docs`
4. Verify Ollama is installed and running
