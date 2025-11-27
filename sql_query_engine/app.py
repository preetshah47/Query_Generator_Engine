"""
FastAPI app entrypoint for the POC.
Run with: uvicorn app:app --reload
"""

from fastapi import FastAPI
from api.controller import router as controller_router

app = FastAPI(title="SQL Query Generator Engine (POC)")

# include the controller router
app.include_router(controller_router, prefix="")

@app.get("/")
def healthcheck():
    return {"status": "ok", "message": "SQL Query Generator Engine running"}
