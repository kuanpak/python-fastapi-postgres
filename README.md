# A Python (FastAPI) app with Postgres, through OpenRiti

The same starter as `python-fastapi`, with one route that talks to Postgres:

```
GET /db   {"select_1": 1, "user": "appuser", "database": "appdb", "server_version": "19.0", ...}
```

**No password is in this repository.** The app reads `DATABASE_PASSWORD` from the environment,
and `workload.yaml` declares where the platform gets it: a `SecretReference` called
`appdb-appuser`. At deploy time the platform renders an `ExternalSecret` for it, and the
External Secrets Operator copies the value in from the platform's secret store.

Three environment variables are plain settings (`DATABASE_HOST`, `DATABASE_NAME`,
`DATABASE_SSLMODE`); two come from the reference (`DATABASE_USER`, `DATABASE_PASSWORD`).

