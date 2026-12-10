import os
from contextlib import contextmanager
import psycopg
from psycopg.rows import dict_row


def get_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    user = os.getenv("POSTGRES_USER", "wiremit_user")
    password = os.getenv("POSTGRES_PASSWORD", "wiremit_pass")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "wiremit_db")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


@contextmanager
def get_db_connection():
    conn = psycopg.connect(get_database_url(), row_factory=dict_row)
    try:
        yield conn
    finally:
        conn.close()