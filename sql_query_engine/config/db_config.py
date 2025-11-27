import os

"""
Central database DSN configuration for the SQL Engine.
For POC this falls back to localhost Odoo DB.
Production can override via environment variable.
"""

DB_DSN = os.getenv(
    "SQL_ENGINE_DSN",
    "dbname=odoo15_db_demo user=odoo15_user password=admin host=localhost port=5432"
    # "dbname=querygen_dev user=querygen_user password=preet123 host=localhost port=5432"
)