import json
from typing import Dict, Any
import psycopg2
from psycopg2.extras import RealDictCursor

from common.exceptions import MetadataError
from .cache import get_cache, seed_cache
from config.db_config import DB_DSN

# Database connection config (update with your dev DB)
# DB_CONFIG = {
#     "dbname": "querygen_dev",
#     "user": "querygen_user",
#     "password": "preet123",
#     "host": "localhost",
#     "port": 5432
# }

# DB_CONFIG = {
#     "dbname": "odoo15_db_demo",
#     "user": "odoo15_user",
#     "password": "admin",
#     "host": "localhost",
#     "port": 5432
# }


class MetadataResolver:
    def __init__(self):
        # In-memory cache for table metadata
        # self._cache: Dict[str, Any] = {}
        self._cache = get_cache()   # <-- use global shared cache

    def _connect_db(self):
        try:
            conn = psycopg2.connect(DB_DSN)
            return conn
        except Exception as e:
            raise MetadataError(f"Failed to connect to DB: {str(e)}")

    def _fetch_table_columns(self, table_name: str) -> Dict[str, Any]:
        """
        Fetch columns names, types and nullability from information_schema.columns
        """
        query = """
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = %s;
        """
        conn = self._connect_db()
        columns = {}
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (table_name,))
                rows = cur.fetchall()
                if not rows:
                    raise MetadataError(f"Table '{table_name}' does not exist in database.")
                for row in rows:
                    columns[row["column_name"]] = {
                        "type": row["data_type"],
                        "nullable": row["is_nullable"] == "YES"
                    }
        finally:
            conn.close()
        return columns

    def _fetch_foreign_keys(self, table_name: str) -> Dict[str, Any]:
        """
        Fetch foreign key relationships from pg_constraint
        """
        query = """
            SELECT
                kcu.column_name AS fk_column,
                ccu.table_name AS referenced_table,
                ccu.column_name AS referenced_column
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
            WHERE tc.constraint_type = 'FOREIGN KEY'
              AND tc.table_name = %s;
        """
        conn = self._connect_db()
        fks = {}
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (table_name,))
                rows = cur.fetchall()
                for row in rows:
                    fks[row["fk_column"]] = {
                        "references": row["referenced_table"],
                        "field": row["referenced_column"]
                    }
        finally:
            conn.close()
        return fks

    def _fetch_primary_key(self, table_name: str) -> Any:
        """
        Fetch primary key column from information_schema
        """
        query = """
            SELECT kcu.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
              ON tc.constraint_name = kcu.constraint_name
              AND tc.table_schema = kcu.table_schema
            WHERE tc.table_name = %s
              AND tc.constraint_type = 'PRIMARY KEY';
        """
        conn = self._connect_db()
        pk_column = None
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (table_name,))
                row = cur.fetchone()
                if row:
                    pk_column = row["column_name"]
        finally:
            conn.close()
        return pk_column

    def get_from_cache(self, table_name: str) -> Dict[str, Any]:
        return self._cache.get(table_name)

    def set_cache(self, table_name: str, metadata: Dict[str, Any]):
        self._cache[table_name] = metadata

    def resolve_table(self, table_name: str) -> Dict[str, Any]:
        """
        Resolve table metadata:
        1. Check cache
        2. If not cached, query DB, build metadata, cache it
        3. Return metadata dict
        """
        table_name_lower = table_name.lower()

        # Return cached if exists
        cached = self.get_from_cache(table_name_lower)
        if cached:
            return cached

        # Fetch from DB
        columns = self._fetch_table_columns(table_name_lower)
        foreign_keys = self._fetch_foreign_keys(table_name_lower)
        primary_key = self._fetch_primary_key(table_name_lower)  # <-- added PK fetch

        # Build metadata
        metadata = {
            "columns": columns,
            "primary_key": primary_key,
            "foreign_keys": foreign_keys
        }

        # Cache for future
        self.set_cache(table_name_lower, metadata)
        # print("CACHE AFTER RESOLVE:", json.dumps(self._cache, indent=4))
        return metadata
    
    # def validate_fields_against_metadata(self, parsed_fields: list, table_metadata: Dict[str, Any]):
    #     """
    #     Validate that parsed fields exist in table metadata (columns or foreign key paths)
    #     Raises ValidationError if a field path is invalid.
    #     """
    #     from common.exceptions import ValidationError

    #     columns = table_metadata.get("columns", {})
    #     foreign_keys = table_metadata.get("foreign_keys", {})

    #     def validate_path(path, current_table_columns, current_table_fks, full_path=""):
    #         segment = path[0]
    #         full_path = f"{full_path}.{segment}" if full_path else segment

    #         if segment in current_table_columns:
    #             # If last segment, valid
    #             if len(path) > 1:
    #                 raise ValidationError(f"Field path '{full_path}' invalid: '{segment}' is not a relation.")
    #         elif segment in current_table_fks:
    #             if len(path) == 1:
    #                 raise ValidationError(f"Field path '{full_path}' invalid: cannot select whole relation '{segment}'.")
    #             else:
    #                 # For relational segment, fetch referenced table metadata from cache
    #                 ref_table = current_table_fks[segment]["references"]
    #                 ref_metadata = self.get_from_cache(ref_table)
    #                 if not ref_metadata:
    #                     raise ValidationError(f"Metadata for referenced table '{ref_table}' not found in cache.")
    #                 validate_path(path[1:], ref_metadata["columns"], ref_metadata["foreign_keys"], full_path)
    #         else:
    #             raise ValidationError(f"Field path '{full_path}' invalid: column or relation '{segment}' does not exist.")

    #     for path in parsed_fields:
    #         validate_path(path, columns, foreign_keys)
