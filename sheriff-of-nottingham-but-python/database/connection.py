"""PostgreSQL database connection management."""

import psycopg2
from psycopg2 import sql


DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "sherriff_of_nottingham",
    "user": "postgres",
    "password": "ict555",
}


def get_connection():
    """Get a new database connection."""
    return psycopg2.connect(**DB_CONFIG)


def test_connection() -> bool:
    """Test if the database connection works."""
    try:
        conn = get_connection()
        conn.close()
        return True
    except Exception:
        return False


def create_database():
    """Create the database if it doesn't exist."""
    config = DB_CONFIG.copy()
    dbname = config.pop("dbname")

    try:
        conn = psycopg2.connect(**config, dbname="postgres")
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
        if not cur.fetchone():
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")
        raise


def init_database() -> bool:
    """Create database and tables on game startup. Returns True if successful."""
    try:
        create_database()
        from database.schema import create_tables

        conn = get_connection()
        create_tables(conn)
        conn.close()
        return True
    except Exception:
        return False
