# Test Python Application

A minimal Python HTTP service for testing structured logs and error notifications.
It uses only the Python standard library.

## Run locally

```powershell
python app.py
```

The service listens on port `3022` by default. `SERVICE_NAME` defaults to
`test-python-application`, which must match the application's onboarding name
and the Elasticsearch `service.name` field.

| Route | Result |
| --- | --- |
| `GET /health` | Health check and info log |
| `GET /success` | Successful response and info log |
| `GET /error` | HTTP 500 response and structured error log |

Error logs are written as one JSON document per line to
`/app/logs/test-python-application.log` in Docker. The event includes a
traceback plus `error.file.path` and `error.line.number` for source navigation.
Mount the log directory into Filebeat to ship these events to Elasticsearch.
