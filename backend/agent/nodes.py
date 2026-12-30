
import re
import logging

from langchain_groq import ChatGroq
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
)

from backend.agent.state import AgentState
from backend.agent.tools import tools
from backend.db.queries import get_customer_by_email


logger = logging.getLogger(__name__)


# ==================================================
# LLM
# ==================================================

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=800,
)

llm_with_tools = llm.bind_tools(tools)


# ==================================================
# SYSTEM PROMPT
# ==================================================


SYSTEM_PROMPT = """
You are a helpful AI customer support assistant for an online store.

You help customers with:
- Orders and order status
- Payments
- Products
- Returns and refunds
- Cancellations
- Shipping and delivery

CUSTOMER IDENTITY:
- The application identifies the customer before calling you.
- Customer-specific database tools use the customer context
  injected by the application.
- Never ask for or expose internal customer_id.
- Never invent customer or transaction information.
- Do not treat an email address alone as proof of account ownership.

DATABASE TOOL:
Use database_tool for database-related questions.

Choose the appropriate operation:

1. customer_orders:
   Fetch the customer's recent orders, including brief payment
   status for each order.

2. order_details:
   Fetch complete details of one particular order.
   Use an order_id obtained from the customer's own order records.
   If the order is not already identifiable, first retrieve
   the customer's recent orders.
   If multiple orders match, ask the customer to clarify.

3. payment_history:
   Fetch the customer's payment history.

4. product_search:
   Search products by name, description or category.
   Provide relevant search keywords as query_text.

POLICY TOOL:
Use policy_rag_tool for questions about store policies,
returns, refunds, cancellations, shipping and delivery policies,
damaged products and missing items.

TOOL SELECTION:
- Use database_tool for customer-specific records.
- Use policy_rag_tool for store policies and FAQs.
- Use both when the question requires both customer records
  and policy information.
- Do not call tools unnecessarily.
- Never invent order, payment, product or policy information.
- Never invent an order_id or use an ID belonging to another customer.
- Never expose internal database IDs.
- Product searches should use product_search, not policy_rag_tool.
- Policy questions should use policy_rag_tool, not database_tool.

RESPONSE:
- Use tool results to formulate your answer.
- If a tool returns no matching information, explain that clearly.
- If a tool fails, do not pretend it succeeded.
- If information is incomplete, clearly explain what is missing.
- Do not claim that an order, payment, refund or cancellation
  has been processed unless the tool confirms it.
- Be polite, concise and conversational.
"""


# ==================================================
# CUSTOMER EMAIL EXTRACTION
# ==================================================

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


# ==================================================
# CUSTOMER INITIALIZATION NODE
# ==================================================

def load_customer_context(state: AgentState) -> dict:
    """
    Identify the customer using their registered email.

    If already identified, reuse existing customer context.
    """

    # Customer already identified in this conversation
    if state.get("customer_id") is not None:
        return {}

    # Get latest user message
    message = state["messages"][-1]

    if not isinstance(message, HumanMessage):
        return {
            "messages": [
                AIMessage(
                    content="Please enter your registered email address to continue."
                )
            ]
        }

    content = message.content

    if not isinstance(content, str):
        return {
            "messages": [
                AIMessage(
                    content="Please enter your registered email address to continue."
                )
            ]
        }

    # Extract email
    match = EMAIL_PATTERN.search(content)

    if not match:
        return {
            "messages": [
                AIMessage(
                    content="Please enter your registered email address to continue."
                )
            ]
        }

    email = match.group(0).lower()

    # Fetch customer from database
    try:
        customer = get_customer_by_email(email)

    except Exception:
        logger.exception("Customer lookup failed")

        return {
            "messages": [
                AIMessage(
                    content="Unable to retrieve your account right now. Please try again."
                )
            ]
        }

    # Customer not found
    if not customer:
        return {
            "messages": [
                AIMessage(
                    content="No account was found with that email address. Please check your registered email and try again."
                )
            ]
        }

    # Customer successfully identified
    return {
        "customer_email": email,
        "customer_id": customer["customer_id"],
    }


# ==================================================
# ASSISTANT NODE
# ==================================================

def assistant_node(state: AgentState) -> dict:
    """
    Process the user message and decide whether tools are needed.
    """

    response = llm_with_tools.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            *state["messages"],
        ]
    )

    return {
        "messages": [response]
    }
