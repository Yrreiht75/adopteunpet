# db/connection.py

import psycopg2
from psycopg2.extras import RealDictCursor
from utils.config import settings


def get_connection():
    """
    Retourne une connexion PostgreSQL vers Supabase
    en utilisant DATABASE_URL depuis .env
    """
    return psycopg2.connect(
        settings.DATABASE_URL,
        cursor_factory=RealDictCursor
    )
