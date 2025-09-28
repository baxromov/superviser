"""State management for the multi-agent framework."""

from typing import TypedDict, Annotated, List
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """State shared between all agents in the graph."""
    messages: Annotated[List[BaseMessage], add_messages]
    next_agent: str
    user_input: str
    final_answer: str