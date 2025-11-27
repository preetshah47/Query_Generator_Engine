import psycopg2
from psycopg2.extras import RealDictCursor
from config.db_config import DB_DSN


class DatabaseConnectionError(Exception):
    """Raised when DB connection fails."""
    pass


class DatabaseExecutor:
    """
    Thin wrapper around psycopg2 for running SQL queries
    and returning rows as Python dictionaries.
    """

    def __init__(self, dsn: str = DB_DSN):
        self.dsn = dsn

    def _get_connection(self):
        try:
            return psycopg2.connect(self.dsn)
        except Exception as e:
            raise DatabaseConnectionError(f"Failed to connect to database: {e}")

    def execute_query(self, sql: str):
        """
        Execute a SELECT SQL statement and return a list
        of dict results.
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cr:
                cr.execute(sql)
                return cr.fetchall()
        finally:
            conn.close()