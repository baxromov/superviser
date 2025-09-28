"""Email agent implementation."""

import logging
from typing import List
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import BaseTool

from agents.base import BaseAgent
from agents.email_agent.tools import send_email, read_emails, search_emails, get_email_content
from agents.email_agent.prompts import SYSTEM_PROMPT, HUMAN_PROMPT
from config import get_llm
from state import AgentState

logger = logging.getLogger(__name__)


class EmailAgent(BaseAgent):
    """Email agent for handling email-related tasks."""

    def __init__(self):
        super().__init__(
            name="Email Agent",
            description="Handles email-related tasks like sending emails, reading emails, and managing email communications"
        )

    def get_tools(self) -> List[BaseTool]:
        """Get email agent tools."""
        return [send_email, read_emails, search_emails, get_email_content]

    def get_prompt_template(self) -> ChatPromptTemplate:
        """Get email agent prompt template."""
        return ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", HUMAN_PROMPT),
            ("placeholder", "{agent_scratchpad}")
        ])

    def create_executor(self) -> AgentExecutor:
        """Create and return an AgentExecutor for email agent."""
        llm = get_llm()
        tools = self.get_tools()
        prompt = self.get_prompt_template()

        agent = create_openai_functions_agent(llm, tools, prompt)

        return AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            return_intermediate_steps=True
        )

    def execute(self, state: AgentState) -> AgentState:
        """Execute email agent with state management."""
        self.log_start()

        try:
            executor = self.create_executor()
            result = executor.invoke({"input": state["user_input"]})

            self.log_completion(result)

            return {
                **state,
                "messages": state["messages"] + [result["output"]],
                "final_answer": result["output"]
            }

        except Exception as e:
            error_msg = f"Email agent error: {str(e)}"
            logger.error(error_msg)
            return {
                **state,
                "messages": state["messages"] + [error_msg],
                "final_answer": error_msg
            }


def create_email_agent() -> AgentExecutor:
    """Factory function to create email agent executor."""
    agent = EmailAgent()
    return agent.create_executor()


def email_agent_node(state: AgentState) -> AgentState:
    """Email agent node function for LangGraph."""
    logger.info("📧 Email Agent started")

    agent = EmailAgent()
    return agent.execute(state)