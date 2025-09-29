"""LangGraph builder for dynamic multi-agent system."""

import logging
from typing import List

from langchain_core.messages import HumanMessage
from langgraph.graph import END, StateGraph

from registry import AGENTS_REGISTRY
from state import AgentState
from supervisor import supervisor

logger = logging.getLogger(__name__)


def create_workflow() -> StateGraph:
    """Create and configure the multi-agent workflow graph."""
    logger.info("🔄 Building multi-agent workflow graph...")

    # Initialize the graph with our state
    workflow = StateGraph(AgentState)

    # Add supervisor node
    workflow.add_node("supervisor", supervisor.route)

    # Dynamically import agent node functions
    def get_agent_node_function(agent_name: str):
        """Dynamically import agent node function by name."""
        try:
            module_path = f".agents.{agent_name.replace('_agent', '')}.agent"
            module = __import__(f"app.supervisor{module_path}", fromlist=[f"{agent_name}_node"])
            return getattr(module, f"{agent_name}_node")
        except (ImportError, AttributeError) as e:
            logger.warning(f"Could not import node function for {agent_name}: {e}")
            return None

    # Build agent node map dynamically
    agent_node_map = {}
    for agent_name in AGENTS_REGISTRY.get_all_agents().keys():
        node_function = get_agent_node_function(agent_name)
        if node_function:
            agent_node_map[agent_name] = node_function

    # Dynamically add agent nodes based on registry
    available_agents = []
    for agent_name, agent_info in AGENTS_REGISTRY.get_all_agents().items():
        if agent_name in agent_node_map:
            workflow.add_node(agent_name, agent_node_map[agent_name])
            available_agents.append(agent_name)
            logger.info(f"✅ Added agent node: {agent_name}")
        else:
            logger.warning(f"⚠️ Agent node function not found for: {agent_name}")

    # Set entry point
    workflow.set_entry_point("supervisor")

    # Create dynamic routing function
    def create_dynamic_router(valid_agents: List[str]):
        """Create a dynamic router function based on available agents."""

        def route_supervisor(state: AgentState) -> str:
            """Route based on supervisor decision."""
            next_agent = state.get("next_agent", "__end__")
            logger.info(f"🎯 Routing to: {next_agent}")

            # Ensure we have a valid route
            if next_agent not in valid_agents + ["__end__"]:
                logger.warning(f"Invalid agent '{next_agent}', routing to end")
                return "__end__"

            return next_agent

        return route_supervisor

    # Create routing edges dynamically
    routing_dict = {agent: agent for agent in available_agents}
    routing_dict["__end__"] = END

    workflow.add_conditional_edges("supervisor", create_dynamic_router(available_agents), routing_dict)

    # Add edges from agents back to supervisor
    for agent_name in available_agents:
        workflow.add_edge(agent_name, "supervisor")

    logger.info("✅ Multi-agent workflow graph built successfully")
    return workflow


async def run_workflow(user_input: str, user_email: str = "default@company.com", user_id: str = "default") -> str:
    """Run the workflow with user input and return the final result."""
    logger.info(f"🚀 Starting workflow with input: {user_input[:100]}...")

    try:
        # Create the workflow
        workflow = create_workflow()
        app = workflow.compile(checkpointer=None)

        # Initialize state
        initial_state = {
            "messages": [HumanMessage(content=user_input)],
            "user_input": user_input,
            "next_agent": "",
            "final_answer": "",
            "routing_count": 0,
            "user_email": user_email,
            "user_id": user_id,
        }

        # Run the workflow (async)
        final_state = await app.ainvoke(initial_state)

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
            self.app = self.workflow.compile(checkpointer=None)
            logger.info("✅ Multi-Agent System initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize system: {e}")
            raise

    async def process_request(
        self, user_input: str, user_email: str = "default@company.com", user_id: str = "default"
    ) -> str:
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
                "final_answer": "",
                "routing_count": 0,
                "user_email": user_email,
                "user_id": user_id,
            }

            # Run the workflow with recursion limit and better error handling (async)
            config = {
                "recursion_limit": 10,  # Reduced limit to prevent infinite loops
                "configurable": {"thread_id": "main", "checkpoint_id": None},
            }
            final_state = await self.app.ainvoke(initial_state, config=config)

            result = final_state.get("final_answer", "No response generated")
            logger.info("✅ Request processed successfully")
            return result

        except Exception as e:
            error_msg = f"❌ Error processing request: {str(e)}"
            logger.error(error_msg)
            return error_msg

    def get_available_agents(self) -> dict:
        """Get information about available agents."""
        return {name: info.description for name, info in AGENTS_REGISTRY.get_all_agents().items()}

    async def health_check(self) -> bool:
        """Check if the system is healthy and ready."""
        try:
            if not self.app:
                return False

            # Try a simple test
            test_state = {
                "messages": [HumanMessage(content="test")],
                "user_input": "test",
                "next_agent": "__end__",
                "final_answer": "",
                "routing_count": 0,
                "user_email": "test@test.com",
                "user_id": "test",
            }

            # This should just route to end (async)
            result = await self.app.ainvoke(test_state)
            return True

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
