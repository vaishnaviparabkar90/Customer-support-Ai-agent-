import os
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from pinecone import Pinecone


# ==========================================
# PINECONE CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

INDEX_NAME = "support2"
NAMESPACE = "customer-support-policies"


# ==========================================
# PINECONE CONNECTION
# ==========================================

@lru_cache(maxsize=1)
def get_index():

    api_key = os.getenv("PINECONE_API_KEY")

    if not api_key:
        raise ValueError(
            "PINECONE_API_KEY not found in .env file."
        )

    client = Pinecone(api_key=api_key)

    return client.Index(INDEX_NAME)