# FastAPI Integration Guide

This guide shows how to easily integrate the multi-agent system into your FastAPI projects.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Basic Integration

```python
from fastapi import FastAPI
from api import process_message, process_conversation, get_system_status

app = FastAPI()

@app.post("/chat")
async def chat(message: str):
    result = process_message(message)
    return result

@app.post("/conversation")
async def conversation(message: str, session_id: str = "default"):
    result = process_conversation(message, session_id)
    return result

@app.get("/status")
async def status():
    return get_system_status()
```

### 3. Run Your FastAPI App

```bash
# Using the example file
python fastapi_example.py

# Or using uvicorn directly
uvicorn your_app:app --host 0.0.0.0 --port 8000 --reload
```

## 📋 API Endpoints

### Complete Example Server

The `fastapi_example.py` provides a complete FastAPI server with all endpoints:

```bash
python fastapi_example.py
```

Then visit `http://localhost:8000/docs` for the interactive API documentation.

### Available Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint with basic info |
| `/status` | GET | System health and available agents |
| `/chat` | POST | Send single message to agents |
| `/conversation` | POST | Conversational chat with context |
| `/stream/chat` | GET | **🔥 Stream chat responses (SSE)** |
| `/stream/conversation` | GET | **🔥 Stream conversation responses (SSE)** |
| `/conversation/{session_id}` | GET | Get conversation history |
| `/conversation/{session_id}` | DELETE | Clear conversation history |
| `/health` | GET | Simple health check |
| `/examples` | GET | Example requests for testing |

### 🚀 Streaming Endpoints (New!)

The streaming endpoints use **Server-Sent Events (SSE)** for real-time responses:

- **`/stream/chat`** - Stream single message responses
- **`/stream/conversation`** - Stream conversation responses with context

**Example streaming request:**
```
GET /stream/chat?message=send hello email to test@example.com&session_id=user123
```

## 🔧 Integration Methods

### Method 1: Using API Wrapper Classes

```python
from fastapi import FastAPI, Depends
from api import MultiAgentAPI, AgentRequest, ConversationRequest

app = FastAPI()
agent_api = MultiAgentAPI(log_level="INFO")

def get_agent_api():
    return agent_api

@app.post("/chat")
async def chat(request: AgentRequest, api: MultiAgentAPI = Depends(get_agent_api)):
    response = api.process_message(request)
    return response
```

### Method 2: Using Convenience Functions

```python
from fastapi import FastAPI
from api import process_message, process_conversation

app = FastAPI()

@app.post("/simple-chat")
async def simple_chat(message: str, session_id: str = None):
    return process_message(message, session_id)

@app.post("/simple-conversation")
async def simple_conversation(message: str, session_id: str = None):
    return process_conversation(message, session_id)
```

### Method 3: Direct System Integration

```python
from fastapi import FastAPI
from graph import MultiAgentSystem

app = FastAPI()
system = MultiAgentSystem()

@app.post("/direct-chat")
async def direct_chat(message: str):
    response = system.process_request(message)
    return {"response": response}
```

## 📝 Request/Response Models

### AgentRequest
```python
{
    "message": "send hello email to john@example.com",
    "session_id": "user123",  # optional
    "context": {              # optional
        "user_id": "123",
        "department": "sales"
    }
}
```

### AgentResponse
```python
{
    "response": "Email sent successfully!",
    "success": true,
    "session_id": "user123",
    "agent_used": "email_agent",
    "error": null
}
```

### ConversationRequest
```python
{
    "message": "I need help with emails",
    "session_id": "user123",
    "conversation_history": [    # optional
        {"role": "user", "message": "previous message"},
        {"role": "assistant", "message": "previous response"}
    ]
}
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file:

```env
# FastAPI Settings
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
FASTAPI_LOG_LEVEL=INFO
FASTAPI_RELOAD=true

# Multi-agent System Settings
FASTAPI_RECURSION_LIMIT=15
FASTAPI_CONVERSATION_HISTORY_LIMIT=20

# Security (optional)
FASTAPI_API_KEY_HEADER=X-API-Key
FASTAPI_API_KEY=your-secret-key
```

### Using Configuration

```python
from fastapi import FastAPI
from fastapi_config import config
from api import MultiAgentAPI

app = FastAPI(
    title=config.title,
    description=config.description,
    version=config.version
)

agent_api = MultiAgentAPI(log_level=config.log_level)
```

## 🔐 Security Example

Add API key authentication:

```python
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi_config import config

def verify_api_key(x_api_key: str = Header(None)):
    if config.api_key and x_api_key != config.api_key:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.post("/secure-chat")
async def secure_chat(
    message: str,
    api_key: str = Depends(verify_api_key)
):
    return process_message(message)
```

## 🧪 Testing Your Integration

### Test with curl

```bash
# Basic chat
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "send hello email to test@example.com"}'

# Conversation with session
curl -X POST "http://localhost:8000/conversation" \
     -H "Content-Type: application/json" \
     -d '{"message": "I need help", "session_id": "test123"}'

# Check status
curl "http://localhost:8000/status"
```

### Test with Python requests

```python
import requests

# Send a message
response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "create an Excel file with sales data"}
)
print(response.json())

# Start a conversation
response = requests.post(
    "http://localhost:8000/conversation",
    json={
        "message": "I need to send some emails",
        "session_id": "user123"
    }
)
print(response.json())
```

## 📦 Complete Integration Example

Here's a complete example for your FastAPI project:

```python
# your_fastapi_app.py
from fastapi import FastAPI, HTTPException
from api import MultiAgentAPI, AgentRequest, ConversationRequest

# Initialize FastAPI
app = FastAPI(title="My App with AI Agents")

# Initialize multi-agent system
agents = MultiAgentAPI()

@app.post("/ai/chat")
async def ai_chat(request: AgentRequest):
    """Let AI agents handle user requests."""
    try:
        response = agents.process_message(request)
        if not response.success:
            raise HTTPException(status_code=500, detail=response.error)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ai/conversation")
async def ai_conversation(request: ConversationRequest):
    """Have ongoing conversations with AI agents."""
    try:
        response = agents.process_conversation(request)
        if not response.success:
            raise HTTPException(status_code=500, detail=response.error)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Your existing endpoints...
@app.get("/")
async def root():
    return {"message": "My app with AI agents!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Run it:

```bash
python your_fastapi_app.py
```

Now your FastAPI app has AI agents that can:
- ✅ Send emails
- ✅ Create Excel files
- ✅ Handle complex multi-step tasks
- ✅ Maintain conversation context
- ✅ Work with your existing API endpoints

## 🎯 Use Cases

1. **Customer Service**: Let agents handle email responses
2. **Data Processing**: Create reports and Excel files automatically
3. **Workflow Automation**: Combine multiple tasks in one request
4. **Chat Interfaces**: Add AI agents to your chat applications
5. **Background Tasks**: Process user requests asynchronously

## 🚀 Production Tips

1. **Use dependency injection** for the MultiAgentAPI instance
2. **Add proper error handling** and logging
3. **Implement rate limiting** for API endpoints
4. **Use session management** for user conversations
5. **Add authentication** if needed
6. **Monitor agent performance** and usage
7. **Set appropriate timeout values** for long-running tasks

## 🌊 Streaming Integration

### Method 4: Adding Streaming Support

For real-time chat experiences, use the streaming endpoints:

```python
from fastapi import FastAPI
from sse_starlette.sse import EventSourceResponse
from streaming_api import stream_message, stream_conversation

app = FastAPI()

@app.get("/stream/chat")
async def stream_chat(message: str, session_id: str = None):
    """Stream chat responses using Server-Sent Events."""
    return EventSourceResponse(
        stream_message(message, session_id),
        media_type="text/event-stream"
    )

@app.get("/stream/conversation")
async def stream_conversation_endpoint(message: str, session_id: str = None):
    """Stream conversation responses using Server-Sent Events."""
    return EventSourceResponse(
        stream_conversation(message, session_id),
        media_type="text/event-stream"
    )
```

### Client-Side Streaming (JavaScript)

```javascript
// Connect to streaming endpoint
const eventSource = new EventSource(
    `/stream/chat?message=${encodeURIComponent(message)}&session_id=${sessionId}`
);

eventSource.onmessage = function(event) {
    const data = JSON.parse(event.data);

    switch(data.type) {
        case 'start':
            console.log('Agent starting...');
            break;
        case 'progress':
            console.log('Progress:', data.content);
            break;
        case 'agent_response':
            console.log('Agent chunk:', data.content);
            break;
        case 'complete':
            console.log('Final response:', data.content);
            eventSource.close();
            break;
        case 'error':
            console.error('Error:', data.content);
            eventSource.close();
            break;
    }
};
```

### Streaming Response Types

The streaming API sends different event types:

| Type | Description |
|------|-------------|
| `start` | Processing begins |
| `progress` | Status updates |
| `agent_start` | Agent begins working |
| `agent_response` | Partial response chunks |
| `complete` | Final complete response |
| `error` | Error occurred |

### Testing Streaming

1. **Start the server:**
   ```bash
   python fastapi_example.py
   ```

2. **Open the demo page:**
   ```bash
   open streaming_demo.html
   ```

3. **Test streaming manually:**
   ```bash
   curl -N "http://localhost:8000/stream/chat?message=hello&session_id=test"
   ```

### Requirements for Streaming

Add to your requirements.txt:
```
sse-starlette>=1.6.5
```

### Benefits of Streaming

✅ **Real-time responses** - Users see progress immediately
✅ **Better UX** - No waiting for long responses
✅ **Progressive display** - Content appears as it's generated
✅ **Error handling** - Immediate feedback on issues
✅ **Connection status** - Know when agents are working

The multi-agent system is now ready to integrate with any FastAPI project with both regular and streaming support! 🎉