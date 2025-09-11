import http
from http import server
import json
from typing import Mapping


class JsonReadException(RuntimeError):
    def __init__(self, msg: str, /, status=http.HTTPStatus.BAD_REQUEST):
        super().__init__(msg, status)
        self.status = status
        self.msg = msg


class JsonHelper:

    def write_json(self, status: http.HTTPStatus, data: Mapping,
                   headers: Mapping[str, str], handler: server.BaseHTTPRequestHandler):
        handler.send_response(status)
        handler.send_header('Content-Type', 'application/json')
        for k, v in headers.items():
            handler.send_header(k, v)
        handler.end_headers()

        js = json.JSONEncoder(indent=4).encode(data)
        handler.wfile.write(js.encode())
        handler.wfile.write(b'\n')

    def read_json(self, handler: server.BaseHTTPRequestHandler) -> dict:
        try:
            MAX_BYTES = 1_048_576 # 1MiB
            cont_len = int(handler.headers.get('Content-Length', 0))
            if cont_len > MAX_BYTES:
                raise JsonReadException("Payload Too Large",
                                        status=http.HTTPStatus.CONTENT_TOO_LARGE)

            b = handler.rfile.read(cont_len)
            if len(b) != cont_len:
                raise JsonReadException("Content-Length Mismatch")

            movie = json.JSONDecoder().decode(b.decode())
            return movie
        except json.JSONDecodeError as e:
            raise JsonReadException(f"body contains badly-formed JSON (at character {e.pos})")
        except ValueError:
            raise JsonReadException(f"request contains bad data")
