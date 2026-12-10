import os
import psycopg
from psycopg.rows import dict_row


def get_database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    if url:
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return url

    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "wiremit_db")
    user = os.getenv("DB_USER", "wiremit_user")
    password = os.getenv("DB_PASSWORD", "wiremit_pass")
    return f"postgresql://{user}:{password}@{host}:{port}/{name}"


def get_db_connection():
    return psycopg.connect(get_database_url(), row_factory=dict_row)
