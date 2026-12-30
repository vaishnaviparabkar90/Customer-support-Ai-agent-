from pinecone import EmbedQuery

from backend.rag.pinecone_client import (
    get_index,
    NAMESPACE
)
from pinecone import (
    EmbedQuery,
    TextQuery,
    FusionClause,
    RrfFusion
)

# ==========================================
# SEMANTIC SEARCH
# ==========================================

def search_store_policies(question: str, top_k: int = 3):

    if not question or not question.strip():
        return []

    index = get_index()

    response = index.documents.search(
    namespace=NAMESPACE,

    top_k=top_k,

    score_by=[
        EmbedQuery(
            field="chunk_text",
            query=question.strip(),
            alias="semantic"
        ),

        TextQuery(
            field="chunk_text",
            query=question.strip(),
            alias="keyword"
        )
    ],

    fusion=RrfFusion(
        clauses={
            "semantic": FusionClause(weight=0.7),
            "keyword": FusionClause(weight=0.3)
        }
    ),

    include_fields=[
        "chunk_text",
        "page_number"
    ]
)

    return [
        {
            "text": match.get("chunk_text", ""),
            "page_number": match.get("page_number")
        }
        for match in response.matches
    ]


# ==========================================
# FORMAT CONTEXT FOR LLM
# ==========================================

def format_context(results):

    return "\n\n".join(
        f"Page {result['page_number']}:\n{result['text']}"
        for result in results
    )


# ==========================================
# TEST RETRIEVAL
# ==========================================
def main():

    print("Customer Support Policy Retrieval")
    print("Type 'exit' to stop.")

    while True:

        question = input("\nCustomer question: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        results = search_store_policies(question)

        if not results:
            print("\nNo relevant information found.")
            continue

        print("\nRetrieved chunks:")

        for result in results:

            print("\n" + "-" * 50)
            print("Page:", result["page_number"])
            print("Text:", result["text"])

        print("\nFormatted context:\n")
        print(format_context(results))


if __name__ == "__main__":
    main()