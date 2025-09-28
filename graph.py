"""LangGraph builder for dynamic multi-agent system."""

import logging
from typing import Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage

from state import AgentState
from supervisor import supervisor
from registry import AGENTS_REGISTRY
from agents.email_agent.agent import email_agent_node
from agents.excel_agent.agent import excel_agent_node

logger = logging.getLogger(__name__)


def create_workflow() -> StateGraph:
    """Create and configure the multi-agent workflow graph."""
    logger.info("🔄 Building multi-agent workflow graph...")

    # Initialize the graph with our state
    workflow = StateGraph(AgentState)

    # Add supervisor node
    workflow.add_node("supervisor", supervisor.route)

    # Dynamically add agent nodes based on registry
    agent_nodes = {
        "email_agent": email_agent_node,
        "excel_agent": excel_agent_node
    }

    for agent_name, agent_info in AGENTS_REGISTRY.get_all_agents().items():
        if agent_name in agent_nodes:
            workflow.add_node(agent_name, agent_nodes[agent_name])
            logger.info(f"✅ Added agent node: {agent_name}")
        else:
            logger.warning(f"⚠️ Agent node function not found for: {agent_name}")

    # Set entry point
    workflow.set_entry_point("supervisor")

    # Add conditional edges from supervisor to agents
    def route_supervisor(state: AgentState) -> Literal["email_agent", "excel_agent", "__end__"]:
        """Route based on supervisor decision."""
        next_agent = state.get("next_agent", "__end__")
        logger.info(f"🎯 Routing to: {next_agent}")
        return next_agent

    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "email_agent": "email_agent",
            "excel_agent": "excel_agent",
            "__end__": END
        }
    )

    # Add edges from agents back to supervisor
    for agent_name in agent_nodes.keys():
        workflow.add_edge(agent_name, "supervisor")

    logger.info("✅ Multi-agent workflow graph built successfully")
    return workflow


def run_workflow(user_input: str) -> str:
    """Run the workflow with user input and return the final result."""
    logger.info(f"🚀 Starting workflow with input: {user_input[:100]}...")

    try:
        # Create the workflow
        workflow = create_workflow()
        app = workflow.compile()

        # Initialize state
        initial_state = {
            "messages": [HumanMessage(content=user_input)],
            "user_input": user_input,
            "next_agent": "",
            "final_answer": ""
        }

        # Run the workflow
        final_state = app.invoke(initial_state)

        logger.info("✅ Workflow completed successfully")
        return final_state.get("final_answer", "No response generated")

    except Exception as e:
        error_msg = f"❌ Workflow execution error: {str(e)}"
        logger.error(error_msg)
        return error_msg


class MultiAgentSystem:
    """Main system class for managing the multi-agent workflow."""

    def __init__(self):
        self.workflow = None
        self.app = None
        self._initialize()

    def _initialize(self):
        """Initialize the workflow and compile the graph."""
        logger.info("🎬 Initializing Multi-Agent System...")

        try:
            self.workflow = create_workflow()
            self.app = self.workflow.compile()
            logger.info("✅ Multi-Agent System initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize system: {e}")
            raise

    def process_request(self, user_input: str) -> str:
        """Process a user request through the agent system."""
        if not self.app:
            raise RuntimeError("System not properly initialized")

        logger.info(f"📝 Processing request: {user_input[:100]}...")

        try:
            # Initialize state
            initial_state = {
                "messages": [HumanMessage(content=user_input)],
                "user_input": user_input,
                "next_agent": "",
                "final_answer": ""
            }

            # Run the workflow with recursion limit
            config = {"recursion_limit": 15}  # Prevent infinite loops
            final_state = self.app.invoke(initial_state, config=config)

            result = final_state.get("final_answer", "No response generated")
            logger.info("✅ Request processed successfully")
            return result

        except Exception as e:
            error_msg = f"❌ Error processing request: {str(e)}"
            logger.error(error_msg)
            return error_msg

    def get_available_agents(self) -> dict:
        """Get information about available agents."""
        return {
            name: info.description
            for name, info in AGENTS_REGISTRY.get_all_agents().items()
        }

    def health_check(self) -> bool:
        """Check if the system is healthy and ready."""
        try:
            if not self.app:
                return False

            # Try a simple test
            test_state = {
                "messages": [HumanMessage(content="test")],
                "user_input": "test",
                "next_agent": "__end__",
                "final_answer": ""
            }

            # This should just route to end
            result = self.app.invoke(test_state)
            return True

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False