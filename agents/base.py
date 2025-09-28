"""Base agent architecture following SOLID principles."""

from abc import ABC, abstractmethod
from typing import List, Callable, Any
from dataclasses import dataclass
from langchain.agents import AgentExecutor
from langchain_core.tools import BaseTool


@dataclass
class AgentInfo:
    """Information about an agent for registration."""
    name: str
    description: str
    factory: Callable[[], AgentExecutor]


class BaseAgent(ABC):
    """Abstract base class for all agents following SOLID principles."""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    @abstractmethod
    def get_tools(self) -> List[BaseTool]:
        """Get the tools available to this agent."""
        pass

    @abstractmethod
    def get_prompt_template(self) -> str:
        """Get the prompt template for this agent."""
        pass

    @abstractmethod
    def create_executor(self) -> AgentExecutor:
        """Create and return an AgentExecutor for this agent."""
        pass

    def log_start(self):
        """Log when agent starts execution."""
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"🤖 {self.name} started")

    def log_completion(self, result: Any):
        """Log when agent completes execution."""
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"✅ {self.name} completed")


class AgentRegistry:
    """Registry for managing available agents using Singleton pattern."""

    _instance = None
    _agents = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def register(self, agent_info: AgentInfo):
        """Register an agent."""
        self._agents[agent_info.name] = agent_info

    def get_agent(self, name: str) -> AgentInfo:
        """Get an agent by name."""
        if name not in self._agents:
            raise KeyError(f"Agent '{name}' not found in registry")
        return self._agents[name]

    def get_all_agents(self) -> dict[str, AgentInfo]:
        """Get all registered agents."""
        return self._agents.copy()

    def get_agent_descriptions(self) -> dict[str, str]:
        """Get descriptions of all agents for supervisor prompts."""
        return {name: info.description for name, info in self._agents.items()}


# Global registry instance
registry = AgentRegistry()