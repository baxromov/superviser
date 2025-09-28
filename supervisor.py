"""Supervisor logic for dynamic agent routing."""

import logging
from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from config import get_llm
from registry import AGENTS_REGISTRY
from state import AgentState

logger = logging.getLogger(__name__)


class SupervisorDecision(BaseModel):
    """Structured output for supervisor decisions."""
    next_agent: str = Field(
        description="The name of the next agent to route to, or '__end__' to finish"
    )
    reasoning: str = Field(
        description="Brief reasoning for the routing decision"
    )


class Supervisor:
    """Dynamic supervisor that routes requests to appropriate agents."""

    def __init__(self):
        self.llm = get_llm()
        self.parser = PydanticOutputParser(pydantic_object=SupervisorDecision)

    def _create_prompt_template(self) -> ChatPromptTemplate:
        """Create dynamic prompt template based on available agents."""
        agents_info = AGENTS_REGISTRY.get_agent_descriptions()

        agents_list = "\n".join([
            f"- {name}: {description}"
            for name, description in agents_info.items()
        ])

        system_prompt = f"""You are a supervisor tasked with managing a conversation between the following agents:

{agents_list}

Given the user input, determine which agent should handle the request next. You can:
1. Route to an appropriate agent by name
2. Return "__end__" if the task is complete or no agent can help

IMPORTANT RULES:
- If an agent has already responded and is asking for more information (like confirmation details), and the user's new input provides that information, route back to the same agent
- If an agent completed a task but is asking for clarification, check if the current user input provides that clarification
- If the conversation context shows the user is responding to an agent's question, continue with that agent
- Only end the conversation if the task is truly complete or impossible

Consider the user's request carefully and route to the most appropriate agent based on their capabilities and conversation context.

{{format_instructions}}"""

        human_prompt = """
User input: {user_input}

Previous conversation: {messages}

Current task status: {current_status}

Which agent should handle this request next?"""

        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt)
        ]).partial(format_instructions=self.parser.get_format_instructions())

    def route(self, state: AgentState) -> AgentState:
        """Route the conversation to the next appropriate agent."""
        logger.info("🧠 Supervisor analyzing request...")

        prompt_template = self._create_prompt_template()

        # Prepare context
        messages_text = "\n".join([
            f"{msg.type}: {msg.content}"
            for msg in state.get("messages", [])
        ])

        current_status = f"Last agent: {state.get('next_agent', 'None')}"

        # Get supervisor decision
        chain = prompt_template | self.llm | self.parser

        try:
            decision = chain.invoke({
                "user_input": state["user_input"],
                "messages": messages_text,
                "current_status": current_status
            })

            logger.info(f"🎯 Supervisor decision: {decision.next_agent} - {decision.reasoning}")

            # Validate agent exists or is __end__
            if decision.next_agent != "__end__":
                if decision.next_agent not in AGENTS_REGISTRY.get_all_agents():
                    logger.warning(f"Agent '{decision.next_agent}' not found, ending conversation")
                    decision.next_agent = "__end__"

            return {
                **state,
                "next_agent": decision.next_agent
            }

        except Exception as e:
            logger.error(f"Supervisor routing error: {e}")
            return {
                **state,
                "next_agent": "__end__"
            }


# Global supervisor instance
supervisor = Supervisor()