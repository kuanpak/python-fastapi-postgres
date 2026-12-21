"""A FastAPI app that talks to Postgres, with no password in the code.

The connection comes from three environment variables: DATABASE_HOST, DATABASE_USER and
DATABASE_PASSWORD. The platform supplies DATABASE_HOST as a plain setting and the other two
from a SecretReference, so this file and this repository hold no credential.

The settings are read on every request, not once at import. An environment variable is fixed
when the process starts, and this is the app's half of that: if the platform ever restarts
the process for a new secret, the very next request reads the new value. Reading at import
would pin the first value for the life of the process even then.
"""

import os
import time

import psycopg
from fastapi import FastAPI, HTTPException

app = FastAPI(title="FastAPI with Postgres")


def settings() -> dict:
    """The connection settings, read now. A missing password is the platform's doing, not the app's."""
    return {
        "host": os.environ.get("DATABASE_HOST", "localhost"),
        "user": os.environ.get("DATABASE_USER", "appuser"),
        "password": os.environ.get("DATABASE_PASSWORD"),
        "dbname": os.environ.get("DATABASE_NAME", "appdb"),
        "sslmode": os.environ.get("DATABASE_SSLMODE", "prefer"),  # TLS when the server offers it
    }


@app.get("/db")
async def db() -> dict:
    """Run a query against Postgres and return what the server says about itself."""
    started = time.perf_counter()
    s = settings()
    if not s["password"]:
        raise HTTPException(status_code=503, detail="DATABASE_PASSWORD is not set")
    try:
        with psycopg.connect(**s, port=5432, connect_timeout=5) as conn:
            one = conn.execute("select 1").fetchone()[0]
            who = conn.execute("select current_user, current_database()").fetchone()
            version = conn.execute("show server_version").fetchone()[0]
    except psycopg.OperationalError as e:
        # The message is the driver's own. It names the host and the user, never the password:
        # a connection that fails on authentication says "password authentication failed".
        raise HTTPException(status_code=503, detail=f"cannot reach Postgres: {e}")
    return {"select_1": one, "user": who[0], "database": who[1], "server_version": version,
            "password_source": "SecretReference appdb-appuser",
            "took_ms": round((time.perf_counter() - started) * 1000, 1)}


@app.get("/")
async def root() -> dict:
    return {"message": "hello from FastAPI with Postgres", "try": "/db"}
