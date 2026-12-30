
import json
import logging

from typing import Annotated, Literal, Optional

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from backend.db.queries import (
    get_orders_by_customer_id,
    get_customer_order_details,
    get_payments_by_customer_id,
    search_products,
)

from backend.rag.ret import (
    search_store_policies,
    format_context,
)


logger = logging.getLogger(__name__)


# ==================================================
# DATABASE TOOL
# ==================================================

@tool
def database_tool(
    operation: Literal[
        "customer_orders",
        "order_details",
        "payment_history",
        "product_search",
    ],
    customer_id: Annotated[int, InjectedState("customer_id")],
    order_id: Optional[int] = None,
    query_text: Optional[str] = None,
) -> str:
    """
    Retrieve customer orders, specific order details,
    payment history, or search products.

    Customer ID is automatically injected from LangGraph state.
    Never ask the customer for their internal customer ID.

    Operations:
    - customer_orders: Fetch recent customer orders.
    - order_details: Fetch details of a particular customer order.
    - payment_history: Fetch customer payment history.
    - product_search: Search products by name or category.
    """

    if customer_id is None:
        return "Customer has not been identified. Please provide a registered email."

    try:

        # ----------------------------------------------
        # 1. CUSTOMER ORDERS
        # ----------------------------------------------

        if operation == "customer_orders":

            result = get_orders_by_customer_id(
                customer_id=customer_id,
            )

        # ----------------------------------------------
        # 2. SPECIFIC ORDER DETAILS
        # ----------------------------------------------

        elif operation == "order_details":

            if order_id is None:
                return (
                    "Please first retrieve the customer's recent orders "
                    "to identify which order they are asking about."
                )

            result = get_customer_order_details(
                order_id=order_id,
                customer_id=customer_id,
            )

        # ----------------------------------------------
        # 3. PAYMENT HISTORY
        # ----------------------------------------------

        elif operation == "payment_history":

            result = get_payments_by_customer_id(
                customer_id=customer_id,
            )

        # ----------------------------------------------
        # 4. PRODUCT SEARCH
        # ----------------------------------------------

        elif operation == "product_search":

            if not query_text or not query_text.strip():
                return "Please provide product search keywords."

            result = search_products(
                query_text=query_text.strip(),
            )

        else:
            return "Unsupported database operation."

        if result is None or result == [] or result == {}:
            return "No matching records found."

        return json.dumps(
            result,
            default=str,
            ensure_ascii=False,
        )

    except Exception:
        logger.exception(
            "Database tool failed for operation: %s",
            operation,
        )

        return (
            "The database service is temporarily unavailable. "
            "Please try again later."
        )


# ==================================================
# POLICY RAG TOOL
# ==================================================

@tool
def policy_rag_tool(question: str) -> str:
    """
    Search store policies and FAQs.

    Use for questions about:
    - Returns
    - Refunds
    - Cancellations
    - Shipping
    - Delivery
    - Damaged or missing products
    - Store policies
    """

    if not question or not question.strip():
        return "Please provide a question to search."

    try:

        documents = search_store_policies(
            question.strip(),
        )

        if not documents:
            return "No relevant policy information was found."

        context = format_context(documents)

        return (
            context
            if context
            else "No relevant policy information was found."
        )

    except Exception:
        logger.exception("Policy RAG tool failed")

        return (
            "The policy search service is temporarily unavailable. "
            "Please try again later."
        )


# ==================================================
# AVAILABLE TOOLS
# ==================================================

tools = [
    database_tool,
    policy_rag_tool,
]

TOOLS = tools
