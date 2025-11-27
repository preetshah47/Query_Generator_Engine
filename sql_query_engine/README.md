# SQL Query Generator Engine (POC)

# Overview
This is the  of the SQL Join Query Generator Engine POC.
It provides a minimal REST API endpoint and a modular project structure
which implement validation, metadata resolution, join planning,
and SQL generation.

# How to run (local)
1. Create a virtualenv:
   
   python3 -m venv query_gen
   source query_gen/bin/activate
   pip install -r requirements.txt


2. Run the server:
   
   uvicorn app:app --reload

3. Endpoints:
    -> GET / health check

    -> POST /generate-sql accepts JSON: