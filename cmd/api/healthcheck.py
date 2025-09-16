from http import server

from .helper_types import Application
from .servers import router


class HealthcheckApi:
    def __init__(self, app: Application):
        self._app = app

    @router.route("/v1/healthcheck", methods=['GET'])
    def handle_healthcheck(self, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.send_header("Content-Type", "plain/text")
        handler.end_headers()

        body = (
            "status: available\n"
            f"environment: {self._app.config.env}\n"
            f"version: {"0.1.0"}\n"
        )

        handler.wfile.write(body.encode())
