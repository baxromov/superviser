"""Supervisor logic for dynamic agent routing."""

import logging

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from config import get_llm
from registry import AGENTS_REGISTRY
from state import AgentState

logger = logging.getLogger(__name__)


class SupervisorDecision(BaseModel):
    """Structured output for supervisor decisions."""

    next_agent: str = Field(description="The name of the next agent to route to, or '__end__' to finish")
    reasoning: str = Field(description="Brief reasoning for the routing decision")


class Supervisor:
    """Dynamic supervisor that routes requests to appropriate agents."""

    def __init__(self):
        self.llm = get_llm()
        self.parser = PydanticOutputParser(pydantic_object=SupervisorDecision)

    def _create_prompt_template(self) -> ChatPromptTemplate:
        """Create dynamic prompt template based on available agents."""
        agents_info = AGENTS_REGISTRY.get_agent_descriptions()

        agents_list = "\n".join([f"- {name}: {description}" for name, description in agents_info.items()])

        system_prompt = f"""You are a supervisor tasked with managing a conversation between the following agents:

{agents_list}

Given the user input, determine which agent should handle the request next. You can:
1. Route to an appropriate agent by name
2. Return "__end__" if the task is complete or no agent can help

IMPORTANT RULES:
- If an agent has already provided a response and completed a task, route to "__end__" unless the user asks for something new
- If an agent has already responded to the current user request, do NOT route back to the same agent again
- Only route to an agent if it hasn't already handled the current user request
- If the final_answer is already set and addresses the user's request, route to "__end__"
- End the conversation when a task is complete or when an agent has already responded appropriately

Consider the user's request carefully and route to the most appropriate agent based on their capabilities and conversation context.

{{format_instructions}}"""

        human_prompt = """
User input: {user_input}

Previous conversation: {messages}

Current task status: {current_status}

Current final answer: {final_answer}

DECISION LOGIC:
- If final_answer is already provided and addresses the user's request, return "__end__"
- If an agent already responded to this specific request, return "__end__"
- Only route to an agent if the request hasn't been handled yet

Which agent should handle this request next?"""

        return ChatPromptTemplate.from_messages([("system", system_prompt), ("human", human_prompt)]).partial(
            format_instructions=self.parser.get_format_instructions()
        )

    def route(self, state: AgentState) -> AgentState:
        """Route the conversation to the next appropriate agent."""
        logger.info("🧠 Supervisor analyzing request...")

        # Check routing count to prevent infinite loops
        routing_count = state.get("routing_count", 0) + 1
        if routing_count > 5:  # Max 5 routing attempts
            logger.warning("Maximum routing attempts reached, ending conversation")
            fallback_response = "I'm having trouble determining the best way to help you. Could you please rephrase your request more specifically?"
            return {**state, "next_agent": "__end__", "final_answer": fallback_response, "routing_count": routing_count}

        prompt_template = self._create_prompt_template()

        # Prepare context
        messages_text = "\n".join([f"{msg.type}: {msg.content}" for msg in state.get("messages", [])])

        current_status = f"Last agent: {state.get('next_agent', 'None')}"

        # Get supervisor decision
        chain = prompt_template | self.llm | self.parser

        try:
            decision = chain.invoke(
                {
                    "user_input": state["user_input"],
                    "messages": messages_text,
                    "current_status": current_status,
                    "final_answer": state.get("final_answer", ""),
                }
            )

            logger.info(f"🎯 Supervisor decision: {decision.next_agent} - {decision.reasoning}")
            logger.info(f"Available agents: {list(AGENTS_REGISTRY.get_all_agents().keys())}")
            logger.info(f"Routing count: {routing_count}")
            logger.info(f"Current final_answer: {state.get('final_answer', 'None')}")

            # Validate agent exists or is __end__
            if decision.next_agent != "__end__":
                if decision.next_agent not in AGENTS_REGISTRY.get_all_agents():
                    logger.warning(f"Agent '{decision.next_agent}' not found, ending conversation")
                    decision.next_agent = "__end__"

            # If ending without using any agent, provide fallback response
            if decision.next_agent == "__end__" and not state.get("final_answer"):
                logger.info("Generating fallback response for end state")
                fallback_response = self._generate_fallback_response(state, decision.reasoning)
                return {
                    **state,
                    "next_agent": decision.next_agent,
                    "final_answer": fallback_response,
                    "routing_count": routing_count,
                }

            return {**state, "next_agent": decision.next_agent, "routing_count": routing_count}

        except Exception as e:
            logger.error(f"Supervisor routing error: {e}")
            fallback_response = "I apologize, but I encountered an error while processing your request. Please try rephrasing your question or contact support if the issue persists."
            routing_count = state.get("routing_count", 0) + 1
            return {**state, "next_agent": "__end__", "final_answer": fallback_response, "routing_count": routing_count}

    def _generate_fallback_response(self, state: AgentState, reasoning: str) -> str:
        """Generate a helpful fallback response when no agent is used."""
        user_input = state.get("user_input", "")

        # Get available agents for suggestion
        available_agents = AGENTS_REGISTRY.get_agent_descriptions()
        agents_list = "\n".join([f"• **{name}**: {description}" for name, description in available_agents.items()])

        response = f"""Hello! I'm here to help you with various tasks using specialized agents.

I understand you said: "{user_input}"

Based on my analysis: {reasoning}

I have the following specialized agents available to assist you:

{agents_list}

How can I help you today? You can:
- Ask me to send emails or check your inbox
- Request help with Excel files or data analysis
- Ask questions about available capabilities

Please let me know what specific task you'd like me to help you with!"""

        return response


# Global supervisor instance
supervisor = Supervisor()
