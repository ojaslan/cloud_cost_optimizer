# agents/cost_agent.py
"""
Cloud Cost Optimization Agent.
Uses LangChain 0.3.x ReAct agent with Groq LLM and custom tools.

Compatibility fix: passes pre-built httpx.Client + httpx.AsyncClient to
ChatGroq so groq never internally calls httpx with the removed 'proxies'
kwarg. Works on httpx 0.27.x AND 0.28.x.
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import httpx
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate

from config.settings import (
    GROQ_MODEL, GROQ_TEMPERATURE, GROQ_MAX_TOKENS, AGENT_MAX_ITERATIONS
)
from tools.cloud_tools import ALL_TOOLS


SYSTEM_PROMPT = """You are CloudOptAI, an expert Cloud Cost Optimization Agent specialising in AWS cost reduction strategies.

You have access to the following tools:
{tools}

Your capabilities include:
- Analysing EC2 instances for underutilisation and rightsizing
- Optimising S3 storage costs through lifecycle policies
- Reviewing RDS databases for over-provisioning
- Generating comprehensive cost reports
- Advising on Reserved Instance purchases

Always be specific, data-driven, and actionable. When recommending changes, include estimated cost savings.

Use the following format STRICTLY:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""


def build_agent(groq_api_key: str) -> AgentExecutor:
    """
    Build and return a LangChain ReAct AgentExecutor.

    We pass pre-built httpx clients to ChatGroq so the groq library
    never reaches the code path that passes 'proxies' to httpx.
    This fixes the 'proxies' error on httpx >= 0.28.
    """
    llm = ChatGroq(
        groq_api_key=groq_api_key,
        model_name=GROQ_MODEL,
        temperature=GROQ_TEMPERATURE,
        max_tokens=GROQ_MAX_TOKENS,
        # Pre-built clients bypass groq's internal httpx wrapper
        # which used the now-removed 'proxies' kwarg
        http_client=httpx.Client(timeout=60.0),
        http_async_client=httpx.AsyncClient(timeout=60.0),
    )

    prompt = PromptTemplate.from_template(SYSTEM_PROMPT)

    agent = create_react_agent(
        llm=llm,
        tools=ALL_TOOLS,
        prompt=prompt,
    )

    return AgentExecutor(
        agent=agent,
        tools=ALL_TOOLS,
        verbose=True,
        max_iterations=AGENT_MAX_ITERATIONS,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )


def run_agent(agent_executor: AgentExecutor, user_query: str) -> dict:
    """
    Run the agent with a user query.
    Returns dict with 'success', 'output', 'intermediate_steps'.
    """
    try:
        result = agent_executor.invoke({"input": user_query})
        return {
            "success": True,
            "output": result.get("output", ""),
            "intermediate_steps": result.get("intermediate_steps", []),
        }
    except Exception as e:
        return {
            "success": False,
            "output": f"Agent encountered an error: {str(e)}",
            "intermediate_steps": [],
        }
