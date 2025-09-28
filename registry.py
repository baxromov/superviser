"""Agent registry configuration and initialization."""

from agents.base import registry, AgentInfo
from agents.email_agent.agent import create_email_agent
from agents.excel_agent.agent import create_excel_agent


def initialize_agents():
    """Initialize and register all agents."""

    # Register Email Agent
    registry.register(AgentInfo(
        name="email_agent",
        description="Handles email-related tasks like sending emails, reading emails, and managing email communications",
        factory=create_email_agent
    ))

    # Register Excel Agent
    registry.register(AgentInfo(
        name="excel_agent",
        description="Creates and manipulates Excel files, generates reports, and handles spreadsheet operations",
        factory=create_excel_agent
    ))


# Initialize agents when module is imported
initialize_agents()

# Export the registry
AGENTS_REGISTRY = registry