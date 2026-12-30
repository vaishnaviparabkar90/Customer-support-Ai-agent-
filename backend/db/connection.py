import os
from functools import lru_cache
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

load_dotenv()

def get_database_url() -> str:
    """Read and validate the Neon Postgres connection string."""
    url = os.getenv("DATABASE_URL", "").strip()
    if not url:
        raise ValueError(
            "DATABASE_URL is missing."
        )
    return url


def get_connection() -> psycopg.Connection:
    """Open a single connection """
    return psycopg.connect(get_database_url(), row_factory=dict_row)


@lru_cache(maxsize=1)
def get_pool(min_size: int = 1, max_size: int = 5) -> ConnectionPool:
    """Create a reusable connection pool """
    return ConnectionPool(
        conninfo=get_database_url(),
        min_size=min_size,
        max_size=max_size,
        kwargs={"row_factory": dict_row},
        open=True,
    )