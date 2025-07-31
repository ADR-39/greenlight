from http import server
from typing import Protocol, runtime_checkable

from .helper_types import Config
from .router import router


@runtime_checkable
class _HasConfig(Protocol):
    config: Config


class HealthcheckApi:
    def __init__(self):
        if not isinstance(self, _HasConfig):
            raise TypeError("Host class must provide 'config' attribute")

    @router.route("/v1/healthcheck", methods=['GET'])
    def handle_healthcheck(self: _HasConfig, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.send_header("Content-Type", "plain/text")
        handler.end_headers()

        body = (
            "status: available\n"
            f"environment: {self.config.env}\n"
            f"version: {"0.1.0"}\n"
        )

        handler.wfile.write(body.encode())
