# syntax=docker/dockerfile:1
# A plain Dockerfile: it builds and runs the app, and nothing else. There is no
# tracing agent in it and no OpenTelemetry package among the dependencies, so
# that any trace this app produces was added by the platform at deploy time.
FROM python:3.13-slim AS build
WORKDIR /build
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.13-slim
WORKDIR /app
COPY --from=build /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=build /usr/local/bin /usr/local/bin
COPY app/ .
# The Stack's contract: the app listens on 8080. No tracing variable is set here.
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
USER nobody
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
