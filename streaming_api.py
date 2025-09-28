"""Streaming API wrapper for the multi-agent system with SSE support."""

import asyncio
import json
import logging
from typing import AsyncGenerator, Dict, List, Optional, Any
from pydantic import BaseModel
from graph import MultiAgentSystem
from langchain_core.messages import HumanMessage
import time

logger = logging.getLogger(__name__)


class StreamingResponse(BaseModel):
    """Response model for streaming."""
    type: str  # "start", "progress", "agent_start", "agent_response", "complete", "error"
    content: str
    session_id: Optional[str] = None
    agent_name: Optional[str] = None
    timestamp: float
    metadata: Optional[Dict[str, Any]] = None


class StreamingMultiAgentAPI:
    """Streaming version of the multi-agent API."""

    def __init__(self, log_level: str = "WARNING"):
        """Initialize the streaming API wrapper."""
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

        self.system = None
        self.conversations: Dict[str, List[Dict[str, str]]] = {}
        self._initialize_system()

    def _initialize_system(self):
        """Initialize the multi-agent system."""
        try:
            self.system = MultiAgentSystem()
            logger.info("✅ Streaming Multi-Agent API initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Streaming Multi-Agent API: {e}")
            raise

    async def stream_message(
        self,
        message: str,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> AsyncGenerator[str, None]:
        """Stream a message response through the agent system."""
        session_id = session_id or "default"

        try:
            # Send start event
            yield self._create_sse_data({
                "type": "start",
                "content": "Processing your request...",
                "session_id": session_id,
                "timestamp": time.time()
            })

            # Add artificial delay to show streaming effect
            await asyncio.sleep(0.1)

            # Build context-aware input if context is provided
            if context:
                context_str = " | ".join([f"{k}: {v}" for k, v in context.items()])
                message_with_context = f"Context: {context_str}\n\nRequest: {message}"
            else:
                message_with_context = message

            yield self._create_sse_data({
                "type": "progress",
                "content": "Analyzing request and selecting appropriate agent...",
                "session_id": session_id,
                "timestamp": time.time()
            })

            await asyncio.sleep(0.2)

            # Process the request (this would be modified to be truly streaming in a real implementation)
            try:
                response = await self._process_request_async(message_with_context)

                yield self._create_sse_data({
                    "type": "agent_start",
                    "content": "Agent is working on your request...",
                    "session_id": session_id,
                    "timestamp": time.time()
                })

                await asyncio.sleep(0.3)

                # Stream the response in chunks
                await self._stream_response_chunks(response, session_id)

                yield self._create_sse_data({
                    "type": "complete",
                    "content": response,
                    "session_id": session_id,
                    "timestamp": time.time()
                })

            except Exception as e:
                yield self._create_sse_data({
                    "type": "error",
                    "content": f"Error processing request: {str(e)}",
                    "session_id": session_id,
                    "timestamp": time.time()
                })

        except Exception as e:
            yield self._create_sse_data({
                "type": "error",
                "content": f"Streaming error: {str(e)}",
                "session_id": session_id,
                "timestamp": time.time()
            })

    async def stream_conversation(
        self,
        message: str,
        session_id: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> AsyncGenerator[str, None]:
        """Stream a conversation response with context."""
        session_id = session_id or "default"

        try:
            # Send start event
            yield self._create_sse_data({
                "type": "start",
                "content": "Starting conversation...",
                "session_id": session_id,
                "timestamp": time.time()
            })

            # Get or create conversation history
            if session_id not in self.conversations:
                self.conversations[session_id] = []

            # Use provided history or session history
            conversation_history = conversation_history or self.conversations[session_id]

            # Add current message to history
            conversation_history.append({"role": "user", "message": message})

            yield self._create_sse_data({
                "type": "progress",
                "content": "Loading conversation context...",
                "session_id": session_id,
                "timestamp": time.time(),
                "metadata": {"history_length": len(conversation_history)}
            })

            await asyncio.sleep(0.2)

            # Build context-aware input
            if len(conversation_history) > 1:
                previous_messages = conversation_history[:-1]
                context_str = " | ".join([
                    f"{msg['role']}: {msg['message']}"
                    for msg in previous_messages[-10:]  # Last 10 messages
                ])
                message_with_context = f"Previous conversation: {context_str}\n\nCurrent request: {message}"
            else:
                message_with_context = message

            yield self._create_sse_data({
                "type": "agent_start",
                "content": "Agent is processing your message...",
                "session_id": session_id,
                "timestamp": time.time()
            })

            # Process the request
            response = await self._process_request_async(message_with_context)

            # Stream the response
            await self._stream_response_chunks(response, session_id)

            # Add response to history
            conversation_history.append({"role": "assistant", "message": response})

            # Keep only last 20 messages
            if len(conversation_history) > 20:
                conversation_history = conversation_history[-20:]

            # Update session history
            self.conversations[session_id] = conversation_history

            yield self._create_sse_data({
                "type": "complete",
                "content": response,
                "session_id": session_id,
                "timestamp": time.time(),
                "metadata": {
                    "conversation_length": len(conversation_history),
                    "final_response": True
                }
            })

        except Exception as e:
            yield self._create_sse_data({
                "type": "error",
                "content": f"Conversation error: {str(e)}",
                "session_id": session_id,
                "timestamp": time.time()
            })

    async def _process_request_async(self, message: str) -> str:
        """Process request asynchronously."""
        # Run the synchronous system in a thread pool
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.system.process_request, message)

    async def _stream_response_chunks(self, response: str, session_id: str):
        """Stream response in chunks for better UX."""
        # Split response into words for streaming effect
        words = response.split()
        chunk_size = max(1, len(words) // 10)  # Aim for ~10 chunks

        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i + chunk_size])
            yield self._create_sse_data({
                "type": "agent_response",
                "content": chunk,
                "session_id": session_id,
                "timestamp": time.time(),
                "metadata": {"chunk_index": i // chunk_size}
            })
            await asyncio.sleep(0.1)  # Small delay between chunks

    def _create_sse_data(self, data: Dict[str, Any]) -> str:
        """Create SSE formatted data."""
        return f"data: {json.dumps(data)}\n\n"

    def clear_conversation(self, session_id: str) -> bool:
        """Clear conversation history for a session."""
        try:
            if session_id in self.conversations:
                del self.conversations[session_id]
            return True
        except Exception as e:
            logger.error(f"Error clearing conversation: {e}")
            return False

    def get_conversation_history(self, session_id: str) -> List[Dict[str, str]]:
        """Get conversation history for a session."""
        return self.conversations.get(session_id, [])


# Global streaming API instance
streaming_api = StreamingMultiAgentAPI()


# Convenience functions for direct usage
async def stream_message(
    message: str,
    session_id: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None
) -> AsyncGenerator[str, None]:
    """Simple function to stream a message response."""
    async for chunk in streaming_api.stream_message(message, session_id, context):
        yield chunk


async def stream_conversation(
    message: str,
    session_id: Optional[str] = None,
    conversation_history: Optional[List[Dict[str, str]]] = None
) -> AsyncGenerator[str, None]:
    """Simple function to stream a conversation response."""
    async for chunk in streaming_api.stream_conversation(message, session_id, conversation_history):
        yield chunk