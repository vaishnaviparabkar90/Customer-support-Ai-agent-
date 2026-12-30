
from typing import Optional

from backend.db.connection import get_connection


# ============================================================
# HELPERS
# ============================================================

def _validate_limit(limit: int, default: int = 10) -> int:
    """Keep database result limits within a safe range."""

    try:
        limit = int(limit)
    except (TypeError, ValueError):
        return default

    return max(1, min(limit, 50))


# ============================================================
# 1. CUSTOMER LOOKUP
# ============================================================

def get_customer_by_email(email: str) -> Optional[dict]:
    """
    Fetch a customer using their registered email.

    Used during initial customer identification.
    """

    if not email or not email.strip():
        return None

    query = """
        SELECT
            customer_id,
            name,
            email
        FROM customers
        WHERE LOWER(email) = LOWER(%s)
        LIMIT 1;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (email.strip(),))
            return cursor.fetchone()


# ============================================================
# 2. CUSTOMER ORDERS
# ============================================================

def get_orders_by_customer_id(
    customer_id: int,
    limit: int = 10,
) -> list[dict]:
    """
    Fetch the current customer's recent orders.

    Includes a brief payment status for each order.
    """

    if customer_id is None:
        return []

    limit = _validate_limit(limit)

    query = """
        SELECT
            o.order_id,
            o.order_date,
            o.order_status,
            o.total_amount,

            p.payment_status,
            p.payment_method,
            p.payment_date

        FROM orders AS o

        LEFT JOIN payments AS p
            ON p.order_id = o.order_id

        WHERE o.customer_id = %s

        ORDER BY o.order_date DESC

        LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (customer_id, limit))
            return cursor.fetchall()


def get_customer_order_details(
    order_id: int,
    customer_id: int,
) -> Optional[dict]:

    if order_id is None or customer_id is None:
        return None

    query = """
        SELECT
            o.order_id, o.order_date, o.order_status, o.total_amount,
            oi.order_item_id, oi.quantity, oi.unit_price,
            pr.product_id, pr.name AS product_name,
            pr.description AS product_description,
            p.payment_id, p.payment_method, p.payment_status,
            p.transaction_id, p.amount AS payment_amount,
            p.payment_date

        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.order_id
        LEFT JOIN products pr ON pr.product_id = oi.product_id
        LEFT JOIN payments p ON p.order_id = o.order_id

        WHERE o.order_id = %s AND o.customer_id = %s
        ORDER BY oi.order_item_id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (order_id, customer_id))
            rows = cursor.fetchall()

    if not rows:
        return None

    first = rows[0]

    return {
        "order_id": first["order_id"],
        "order_date": first["order_date"],
        "order_status": first["order_status"],
        "total_amount": first["total_amount"],

        "items": [
            {
                "product_id": r["product_id"],
                "product_name": r["product_name"],
                "product_description": r["product_description"],
                "quantity": r["quantity"],
                "unit_price": r["unit_price"],
            }
            for r in rows if r["order_item_id"] is not None
        ],

        "payment": (
            {
                "payment_id": first["payment_id"],
                "payment_method": first["payment_method"],
                "payment_status": first["payment_status"],
                "transaction_id": first["transaction_id"],
                "amount": first["payment_amount"],
                "payment_date": first["payment_date"],
            }
            if first["payment_id"] is not None else None
        ),
    }



# ============================================================
# 4. CUSTOMER PAYMENT HISTORY
# ============================================================

def get_payments_by_customer_id(
    customer_id: int,
    limit: int = 10,
) -> list[dict]:
    """
    Fetch payment history belonging to the current customer.

    Includes the associated order information.
    """

    if customer_id is None:
        return []

    limit = _validate_limit(limit)

    query = """
        SELECT
            p.payment_id,
            p.order_id,
            p.payment_method,
            p.payment_status,
            p.transaction_id,
            p.amount,
            p.payment_date,

            o.order_status,
            o.order_date

        FROM payments AS p

        INNER JOIN orders AS o
            ON o.order_id = p.order_id

        WHERE o.customer_id = %s

        ORDER BY p.payment_date DESC

        LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (customer_id, limit))
            return cursor.fetchall()


# ============================================================
# 5. PRODUCT SEARCH
# ============================================================

def search_products(
    query_text: str,
    limit: int = 5,
) -> list[dict]:
    """
    Search active products by name, description, or category.

    Does not expose arbitrary SQL to the LLM.
    """

    if not query_text or not query_text.strip():
        return []

    limit = _validate_limit(limit, default=5)
    search_term = f"%{query_text.strip()}%"

    query = """
        SELECT
            product_id,
            name,
            description,
            price,
            stock_quantity,
            category

        FROM products

        WHERE
            is_active = TRUE
            AND (
                name ILIKE %s
                OR description ILIKE %s
                OR category ILIKE %s
            )

        ORDER BY
            CASE
                WHEN name ILIKE %s THEN 0
                ELSE 1
            END,
            name

        LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                query,
                (
                    search_term,
                    search_term,
                    search_term,
                    search_term,
                    limit,
                ),
            )

            return cursor.fetchall()
