import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "user": "postgres",
    "password": "123",
    "host": "localhost",
    "database": "car_repair_workshop",
    "port": 5432
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def fetchall(query, params=None):
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, params or ())
            return cur.fetchall()

def execute(query, params=None):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params or ())
            conn.commit()