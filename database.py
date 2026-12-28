"""PostgreSQL storage. Connection settings come from the .env file."""
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()
DB_NAME = "feedback"


def init_db() -> None:
    with psycopg.connect(dbname="postgres", autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,)).fetchone()
        if not exists:
            conn.execute(f"CREATE DATABASE {DB_NAME}")
    with psycopg.connect(dbname=DB_NAME) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS results (
            id SERIAL PRIMARY KEY,
            feedback TEXT UNIQUE NOT NULL,
            sentiment TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            summary TEXT NOT NULL,
            created_at TIMESTAMPTZ DEFAULT now())""")


def save(feedback: str, result) -> None:
    with psycopg.connect(dbname=DB_NAME) as conn:
        conn.execute(
            """INSERT INTO results (feedback, sentiment, category, priority, summary)
               VALUES (%s, %s, %s, %s, %s)
               ON CONFLICT (feedback) DO UPDATE SET sentiment = EXCLUDED.sentiment,
               category = EXCLUDED.category, priority = EXCLUDED.priority,
               summary = EXCLUDED.summary""",
            (feedback, result.sentiment, result.category, result.priority, result.summary),
        )


def fetch_all() -> list[dict]:
    with psycopg.connect(dbname=DB_NAME, row_factory=dict_row) as conn:
        return conn.execute("SELECT * FROM results ORDER BY id").fetchall()
