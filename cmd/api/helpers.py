from abc import ABC, abstractmethod
import http
from http import server
import json
import re
from typing import Mapping, override
from urllib.parse import ParseResult, parse_qs, urlparse

from pydantic import BaseModel, Field, field_validator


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


class ParamExtractorStrategy(ABC):
    @abstractmethod
    def read(self, param: str) -> str | None: ...


class PathParamExtractorStrategy(ParamExtractorStrategy):

    def __init__(self, path: str, pattern: re.Pattern[str]):
        self._path = path
        self._pattern = pattern

    @override
    def read(self, param: str) -> str | None:
        return (m := self._pattern.match(self._path)) and m.group(param)


class QueryParamExtractorStrategy(ParamExtractorStrategy):

    def __init__(self, path: str):
        parsed_url: ParseResult = urlparse(path)
        self._query_params = {
            k: v[0]
            for k, v in parse_qs(parsed_url.query).items()
        }

    @override
    def read(self, param: str) -> str | None:
        return self._query_params.get(param, '')


class ParamExtractor:

    def __init__(self, strategy: ParamExtractorStrategy):
        self._strategy = strategy

    def _read(self, param: str):
        return self._strategy.read(param)

    def read_int(self, param: str, default=0):
        try:
            s = self._read(param)
            if not s:
                return default

            return int(s)
        except ValueError:
            return default

    def read_str(self, param: str, default=''):
        s = self._read(param)
        return default if not s else s

    def read_csv(self, param: str, default=None):
        if default is None:
            default = []

        csv = self._read(param)
        return default if not csv else csv.split(',')


