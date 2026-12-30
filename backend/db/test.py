from dotenv import load_dotenv
from db.queries import get_customer_by_email, get_orders_by_customer_id

load_dotenv()
customer = get_customer_by_email("aarav@example.com")
print("Customer:", customer)
if customer:
    print("Orders:", get_orders_by_customer_id(customer["customer_id"]))