"""State management for the multi-agent framework."""

from typing import Annotated, List, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State shared between all agents in the graph."""

    messages: Annotated[List[BaseMessage], add_messages]
    next_agent: str
    user_input: str
    final_answer: str
    routing_count: int  # Track how many times we've routed to prevent loops
    user_email: str  # User email for tool authentication
    user_id: str  # User ID for context
