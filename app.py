import json
import os
import traceback
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

PORT = int(os.environ.get("PORT", "3022"))
SERVICE_NAME = os.environ.get("SERVICE_NAME", "test-python-application")
LOG_FILE_PATH = Path(os.environ.get("LOG_FILE_PATH", "./logs/test-python-application.log"))
LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)


def log(level, message, request_id, status_code, error=None):
    entry = {
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "log.level": level,
        "service.name": SERVICE_NAME,
        "request.id": request_id,
        "http.response.status_code": status_code,
        "message": message,
    }
    if error:
        frames = traceback.extract_tb(error.__traceback__)
        source_frame = frames[-1] if frames else None
        entry["error"] = {
            "message": str(error),
            "stack": traceback.format_exc(),
        }
        entry["error.file.path"] = source_frame.filename if source_frame else None
        entry["error.line.number"] = source_frame.lineno if source_frame else None

    with LOG_FILE_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(entry) + "\n")
    print(json.dumps(entry), flush=True)


class ApplicationHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request_id = self.headers.get("X-Request-ID", str(uuid4()))
        route = urlparse(self.path).path

        if route == "/health":
            log("info", "Health check succeeded", request_id, 200)
            self._respond(200, {"success": True, "service": SERVICE_NAME, "requestId": request_id})
            return

        if route == "/success":
            log("info", "Sample operation completed successfully", request_id, 200)
            self._respond(200, {"success": True, "service": SERVICE_NAME, "requestId": request_id})
            return

        if route == "/error":
            try:
                raise RuntimeError("Sample Python application error for alert testing")
            except RuntimeError as error:
                log("error", "Sample operation failed", request_id, 500, error)
                self._respond(500, {
                    "success": False,
                    "service": SERVICE_NAME,
                    "requestId": request_id,
                    "error": str(error),
                })
            return

        log("warn", "Route not found", request_id, 404)
        self._respond(404, {"success": False, "error": "Route not found", "requestId": request_id})

    def _respond(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, _format, *_args):
        return


server = ThreadingHTTPServer(("0.0.0.0", PORT), ApplicationHandler)
print(f"{SERVICE_NAME} listening on port {PORT}", flush=True)
server.serve_forever()
