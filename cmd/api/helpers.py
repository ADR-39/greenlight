import http
from http import server
from io import FileIO
import json
from typing import Mapping, Protocol, runtime_checkable


def forbid_direct_instantiation(self, abstract_cls):
        if self.__class__ is abstract_cls: # direct instantiation
            raise NotImplementedError("This is a mixin class - inherit it, don't instantiate")


@runtime_checkable
class ProvidesJsonMixin(Protocol):
    def write_json(self, status: http.HTTPStatus, data: Mapping,
                   headers: Mapping[str, str], handler: server.BaseHTTPRequestHandler): ...
    def read_json(self, handler: server.BaseHTTPRequestHandler) -> dict: ...


class JsonMixinReadException(RuntimeError):
        def __init__(self, msg: str, /, status=http.HTTPStatus.BAD_REQUEST):
            super().__init__(msg, status)
            self.status = status
            self.msg = msg


class JsonMixin:
    def __init__(self, *args, **kwargs):
        forbid_direct_instantiation(self, JsonMixin)
        super().__init__(*args, **kwargs)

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
                raise JsonMixinReadException("Payload Too Large",
                                        status=http.HTTPStatus.CONTENT_TOO_LARGE)

            b = handler.rfile.read(cont_len)
            if len(b) != cont_len:
                raise JsonMixinReadException("Content-Length Mismatch")

            movie = json.JSONDecoder().decode(b.decode())
            return movie
        except json.JSONDecodeError as e:
            raise JsonMixinReadException(f"body contains badly-formed JSON (at character {e.pos})")
        except ValueError:
            raise JsonMixinReadException(f"request contains bad data")
