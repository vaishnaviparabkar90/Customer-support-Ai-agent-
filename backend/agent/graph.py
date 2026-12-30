
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import InMemorySaver

from langchain_core.messages import HumanMessage, AIMessage

from backend.agent.state import AgentState
from backend.agent.nodes import (
    load_customer_context,
    assistant_node,
)
from backend.agent.tools import tools


# ==================================================
# ROUTING FUNCTIONS
# ==================================================

def route_after_customer_initialization(state: AgentState) -> str:
    """
    Continue only when the customer has been identified.
    Otherwise, end after asking the user for their email
    or explaining that the customer could not be found.
    """

    if state.get("customer_id") is not None:
        return "assistant"

    return "end"


def route_after_assistant(state: AgentState) -> str:
    """
    Check whether the assistant wants to execute tools.
    """

    last_message = state["messages"][-1]

    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"

    return "end"


# ==================================================
# BUILD GRAPH
# ==================================================

builder = StateGraph(AgentState)


# Nodes
builder.add_node(
    "load_customer_context",
    load_customer_context,
)

builder.add_node(
    "assistant",
    assistant_node,
)

builder.add_node(
    "tools",
    ToolNode(
        tools,
        handle_tool_errors=True,
    ),
)


# ==================================================
# GRAPH EDGES
# ==================================================

# START -> Customer initialization
builder.add_edge(
    START,
    "load_customer_context",
)


# Customer initialization -> Assistant / END
builder.add_conditional_edges(
    "load_customer_context",
    route_after_customer_initialization,
    {
        "assistant": "assistant",
        "end": END,
    },
)


# Assistant -> Tools / END
builder.add_conditional_edges(
    "assistant",
    route_after_assistant,
    {
        "tools": "tools",
        "end": END,
    },
)


# Tools -> Assistant
builder.add_edge(
    "tools",
    "assistant",
)


# ==================================================
# CHECKPOINTING
# ==================================================

checkpointer = InMemorySaver()

graph = builder.compile(
    checkpointer=checkpointer,
)


# ==================================================
# INVOKE AGENT
# ==================================================

def invoke_agent(user_message: str, thread_id: str) -> str:

    config = {
        "configurable": {
            "thread_id": thread_id,
        },
        "recursion_limit": 15,
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content=user_message)
            ]
        },
        config=config,
    )

    last_message = result["messages"][-1]

    return last_message.content
