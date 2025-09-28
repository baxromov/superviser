"""Excel agent implementation."""

import logging
from typing import List
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import BaseTool

from agents.base import BaseAgent
from agents.excel_agent.tools import create_excel_file, read_excel_file, create_excel_report, analyze_excel_data
from agents.excel_agent.prompts import SYSTEM_PROMPT, HUMAN_PROMPT
from config import get_llm
from state import AgentState

logger = logging.getLogger(__name__)


class ExcelAgent(BaseAgent):
    """Excel agent for handling Excel-related tasks."""

    def __init__(self):
        super().__init__(
            name="Excel Agent",
            description="Creates and manipulates Excel files, generates reports, and handles spreadsheet operations"
        )

    def get_tools(self) -> List[BaseTool]:
        """Get Excel agent tools."""
        return [create_excel_file, read_excel_file, create_excel_report, analyze_excel_data]

    def get_prompt_template(self) -> ChatPromptTemplate:
        """Get Excel agent prompt template."""
        return ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", HUMAN_PROMPT),
            ("placeholder", "{agent_scratchpad}")
        ])

    def create_executor(self) -> AgentExecutor:
        """Create and return an AgentExecutor for Excel agent."""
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
        """Execute Excel agent with state management."""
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
            error_msg = f"Excel agent error: {str(e)}"
            logger.error(error_msg)
            return {
                **state,
                "messages": state["messages"] + [error_msg],
                "final_answer": error_msg
            }


def create_excel_agent() -> AgentExecutor:
    """Factory function to create Excel agent executor."""
    agent = ExcelAgent()
    return agent.create_executor()


def excel_agent_node(state: AgentState) -> AgentState:
    """Excel agent node function for LangGraph."""
    logger.info("📊 Excel Agent started")

    agent = ExcelAgent()
    return agent.execute(state)