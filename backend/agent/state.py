
from typing import Annotated
from typing_extensions import TypedDict, NotRequired

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):

    # Conversation history
    messages: Annotated[list[AnyMessage], add_messages]

    # Customer identity
    customer_email: NotRequired[str | None]
    customer_id: NotRequired[int | None]
