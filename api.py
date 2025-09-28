"""FastAPI-ready interface for the multi-agent system."""

import logging
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from graph import MultiAgentSystem

logger = logging.getLogger(__name__)


class AgentRequest(BaseModel):
    """Request model for agent interactions."""
    message: str
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class AgentResponse(BaseModel):
    """Response model for agent interactions."""
    response: str
    success: bool
    session_id: Optional[str] = None
    agent_used: Optional[str] = None
    error: Optional[str] = None


class ConversationRequest(BaseModel):
    """Request model for conversation with context."""
    message: str
    conversation_history: Optional[List[Dict[str, str]]] = None
    session_id: Optional[str] = None


class ConversationResponse(BaseModel):
    """Response model for conversation with context."""
    response: str
    success: bool
    conversation_history: List[Dict[str, str]]
    session_id: Optional[str] = None
    agent_used: Optional[str] = None
    error: Optional[str] = None


class AgentInfo(BaseModel):
    """Model for agent information."""
    name: str
    description: str


class SystemStatus(BaseModel):
    """Model for system status."""
    healthy: bool
    agents_count: int
    available_agents: List[AgentInfo]
    error: Optional[str] = None


class MultiAgentAPI:
    """FastAPI-ready wrapper for the multi-agent system."""

    def __init__(self, log_level: str = "WARNING"):
        """Initialize the API wrapper."""
        # Set logging level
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
            logger.info("✅ Multi-Agent API initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Multi-Agent API: {e}")
            raise

    def process_message(self, request: AgentRequest) -> AgentResponse:
        """Process a single message through the agent system."""
        try:
            if not self.system:
                raise RuntimeError("System not initialized")

            # Build context-aware input if context is provided
            if request.context:
                context_str = " | ".join([f"{k}: {v}" for k, v in request.context.items()])
                message_with_context = f"Context: {context_str}\n\nRequest: {request.message}"
            else:
                message_with_context = request.message

            response = self.system.process_request(message_with_context)

            return AgentResponse(
                response=response,
                success=True,
                session_id=request.session_id
            )

        except Exception as e:
            error_msg = f"Error processing message: {str(e)}"
            logger.error(error_msg)
            return AgentResponse(
                response="",
                success=False,
                session_id=request.session_id,
                error=error_msg
            )

    def process_conversation(self, request: ConversationRequest) -> ConversationResponse:
        """Process a message with conversation context."""
        try:
            if not self.system:
                raise RuntimeError("System not initialized")

            session_id = request.session_id or "default"

            # Get or create conversation history
            if session_id not in self.conversations:
                self.conversations[session_id] = []

            # Use provided history or session history
            conversation_history = request.conversation_history or self.conversations[session_id]

            # Add current message to history
            conversation_history.append({"role": "user", "message": request.message})

            # Build context-aware input
            if len(conversation_history) > 1:
                previous_messages = conversation_history[:-1]
                context_str = " | ".join([
                    f"{msg['role']}: {msg['message']}"
                    for msg in previous_messages[-10:]  # Last 10 messages
                ])
                message_with_context = f"Previous conversation: {context_str}\n\nCurrent request: {request.message}"
            else:
                message_with_context = request.message

            response = self.system.process_request(message_with_context)

            # Add response to history
            conversation_history.append({"role": "assistant", "message": response})

            # Keep only last 20 messages
            if len(conversation_history) > 20:
                conversation_history = conversation_history[-20:]

            # Update session history
            self.conversations[session_id] = conversation_history

            return ConversationResponse(
                response=response,
                success=True,
                conversation_history=conversation_history,
                session_id=session_id
            )

        except Exception as e:
            error_msg = f"Error processing conversation: {str(e)}"
            logger.error(error_msg)
            return ConversationResponse(
                response="",
                success=False,
                conversation_history=request.conversation_history or [],
                session_id=request.session_id,
                error=error_msg
            )

    def get_system_status(self) -> SystemStatus:
        """Get system health and available agents."""
        try:
            if not self.system:
                return SystemStatus(
                    healthy=False,
                    agents_count=0,
                    available_agents=[],
                    error="System not initialized"
                )

            # Check system health
            is_healthy = self.system.health_check()

            # Get available agents
            agents_dict = self.system.get_available_agents()
            available_agents = [
                AgentInfo(name=name, description=description)
                for name, description in agents_dict.items()
            ]

            return SystemStatus(
                healthy=is_healthy,
                agents_count=len(available_agents),
                available_agents=available_agents
            )

        except Exception as e:
            error_msg = f"Error getting system status: {str(e)}"
            logger.error(error_msg)
            return SystemStatus(
                healthy=False,
                agents_count=0,
                available_agents=[],
                error=error_msg
            )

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


# Global API instance - can be imported and used directly
multi_agent_api = MultiAgentAPI()


# Convenience functions for direct usage
def process_message(message: str, session_id: Optional[str] = None, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Simple function to process a message and return response."""
    request = AgentRequest(message=message, session_id=session_id, context=context)
    response = multi_agent_api.process_message(request)
    return response.dict()


def process_conversation(message: str, session_id: Optional[str] = None, conversation_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
    """Simple function to process a conversation message and return response."""
    request = ConversationRequest(message=message, session_id=session_id, conversation_history=conversation_history)
    response = multi_agent_api.process_conversation(request)
    return response.dict()


def get_system_status() -> Dict[str, Any]:
    """Simple function to get system status."""
    return multi_agent_api.get_system_status().dict()