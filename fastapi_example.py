"""FastAPI integration example for the multi-agent system with streaming support."""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse
import uvicorn
from typing import Optional
import logging

# Import our API wrappers
from api import (
    MultiAgentAPI,
    AgentRequest,
    AgentResponse,
    ConversationRequest,
    ConversationResponse,
    SystemStatus,
    process_message,
    process_conversation,
    get_system_status
)

# Import streaming API
from streaming_api import (
    StreamingMultiAgentAPI,
    stream_message,
    stream_conversation
)

# Initialize FastAPI app
app = FastAPI(
    title="Multi-Agent System API",
    description="API for interacting with the multi-agent system (Email & Excel agents)",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure as needed for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the multi-agent API
agent_api = MultiAgentAPI(log_level="INFO")


# Dependency to get the API instance
def get_agent_api() -> MultiAgentAPI:
    return agent_api


@app.get("/", response_model=dict)
async def root():
    """Root endpoint with basic info."""
    return {
        "message": "Multi-Agent System API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "/status"
    }


@app.get("/status", response_model=SystemStatus)
async def system_status(api: MultiAgentAPI = Depends(get_agent_api)):
    """Get system health status and available agents."""
    try:
        status = api.get_system_status()
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting system status: {str(e)}")


@app.post("/chat", response_model=AgentResponse)
async def chat_with_agents(
    request: AgentRequest,
    api: MultiAgentAPI = Depends(get_agent_api)
):
    """Send a single message to the agents and get a response."""
    try:
        response = api.process_message(request)

        if not response.success:
            raise HTTPException(status_code=500, detail=response.error)

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")


@app.post("/conversation", response_model=ConversationResponse)
async def conversation_with_agents(
    request: ConversationRequest,
    api: MultiAgentAPI = Depends(get_agent_api)
):
    """Have a conversation with agents maintaining context."""
    try:
        response = api.process_conversation(request)

        if not response.success:
            raise HTTPException(status_code=500, detail=response.error)

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing conversation: {str(e)}")


@app.delete("/conversation/{session_id}")
async def clear_conversation(
    session_id: str,
    api: MultiAgentAPI = Depends(get_agent_api)
):
    """Clear conversation history for a session."""
    try:
        success = api.clear_conversation(session_id)

        if success:
            return {"message": f"Conversation history cleared for session {session_id}"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear conversation")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing conversation: {str(e)}")


@app.get("/conversation/{session_id}")
async def get_conversation_history(
    session_id: str,
    api: MultiAgentAPI = Depends(get_agent_api)
):
    """Get conversation history for a session."""
    try:
        history = api.get_conversation_history(session_id)
        return {"session_id": session_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting conversation history: {str(e)}")


# Health check endpoint for load balancers
@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "healthy", "service": "multi-agent-api"}


# Alternative simple endpoints using convenience functions
@app.post("/simple/chat")
async def simple_chat(message: str, session_id: Optional[str] = None):
    """Simplified chat endpoint using convenience function."""
    try:
        result = process_message(message, session_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/simple/conversation")
async def simple_conversation(message: str, session_id: Optional[str] = None):
    """Simplified conversation endpoint using convenience function."""
    try:
        result = process_conversation(message, session_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# STREAMING ENDPOINTS
@app.get("/stream/chat")
async def stream_chat(message: str, session_id: Optional[str] = None):
    """Stream a chat response using Server-Sent Events."""
    try:
        return EventSourceResponse(
            stream_message(message, session_id),
            media_type="text/event-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error streaming chat: {str(e)}")


@app.get("/stream/conversation")
async def stream_conversation_endpoint(message: str, session_id: Optional[str] = None):
    """Stream a conversation response using Server-Sent Events."""
    try:
        return EventSourceResponse(
            stream_conversation(message, session_id),
            media_type="text/event-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error streaming conversation: {str(e)}")


# Example usage endpoints for demonstration
@app.get("/examples")
async def get_examples():
    """Get example requests for testing the API."""
    return {
        "simple_email": {
            "endpoint": "/chat",
            "method": "POST",
            "body": {
                "message": "send hello email to john@example.com",
                "session_id": "user123"
            }
        },
        "streaming_email": {
            "endpoint": "/stream/chat?message=send hello email to john@example.com&session_id=user123",
            "method": "GET",
            "description": "Streaming chat with SSE"
        },
        "excel_task": {
            "endpoint": "/chat",
            "method": "POST",
            "body": {
                "message": "create an Excel file with sales data",
                "session_id": "user123"
            }
        },
        "streaming_conversation": {
            "endpoint": "/stream/conversation?message=I need help with my emails&session_id=user123",
            "method": "GET",
            "description": "Streaming conversation with SSE"
        },
        "conversation": {
            "endpoint": "/conversation",
            "method": "POST",
            "body": {
                "message": "I need help with my emails",
                "session_id": "user123"
            }
        }
    }


if __name__ == "__main__":
    # Run the FastAPI app
    uvicorn.run(
        "fastapi_example:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )