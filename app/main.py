"""A FastAPI app that talks to Postgres, with no password in the code.

The connection comes from three environment variables: DATABASE_HOST, DATABASE_USER and
DATABASE_PASSWORD. The platform supplies the first as a plain setting and the other two from a
SecretReference, so this file and this repository hold no credential.
"""

import os
import time

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI(title="FastAPI with Postgres")

HOST = os.environ.get("DATABASE_HOST", "localhost")  # set by workload.yaml
USER = os.environ.get("DATABASE_USER", "appuser")
PASSWORD = os.environ.get("DATABASE_PASSWORD")
NAME = os.environ.get("DATABASE_NAME", "appdb")


@app.get("/db")
async def db() -> dict:
    """Run a query against Postgres and return what the server says about itself."""
    started = time.perf_counter()
    if not PASSWORD:
        raise HTTPException(status_code=503, detail="DATABASE_PASSWORD is not set")
    try:
        with psycopg.connect(host=HOST, port=5432, dbname=NAME, user=USER, password=PASSWORD,
                             connect_timeout=5, sslmode=require_tls()) as conn:
            one = conn.execute("select 1").fetchone()[0]
            who = conn.execute("select current_user, current_database()").fetchone()
            version = conn.execute("show server_version").fetchone()[0]
    except psycopg.OperationalError as e:
        raise HTTPException(status_code=503, detail=f"cannot reach Postgres: {e.strinfo}")
    return {"select_1": one, "user": who[0], "database": who[1], "server_version": version,
            "password_source": "SecretReference appdb-appuser",
            "took_ms": round((time.perf_counter() - started) * 1000, 1)}


def require_tls() -> str:
    """TLS when the server offers it; this Postgres has a cert from its operator."""
    return os.environ.get("DATABASE_SSLMODE", "prefer")


@app.get("/")
async def root() -> dict:
    return {"message": "hello from FastAPI with Postgres", "try": "/db"}
