
from backend.agent.graph import invoke_agent


# Use the same ID for the entire conversation.
THREAD_ID = "customer-support-session-001"


while True:

    user_input = input("\nCustomer: ").strip()

    if user_input.lower() in ["exit", "quit"]:
        break

    response = invoke_agent(
        user_message=user_input,
        thread_id=THREAD_ID,
    )

    print("\nAssistant:", response)
