import http
from http import server
import json
from typing import Mapping

from cmd.api.helpers import JsonHelper


class ErrorHandler:

    def __init__(self, json_helper: JsonHelper):
        self._json_helper = json_helper

    def send_error_response(self,
                            status: http.HTTPStatus,
                            handler: server.BaseHTTPRequestHandler,
                            msg: str):
        res = {"error": msg}
        self._json_helper.write_json(status=status, data=res, headers={}, handler=handler)

    def send_not_found_response(self, handler: server.BaseHTTPRequestHandler):
        msg = "the requested resource could not be found"
        self.send_error_response(http.HTTPStatus.NOT_FOUND, handler, msg)

    def send_internal_server_error_response(self, handler: server.BaseHTTPRequestHandler):
        msg = "the server encountered a problem and could not process your request"
        self.send_error_response(http.HTTPStatus.INTERNAL_SERVER_ERROR, handler, msg)

    def send_method_not_allowed_response(self, handler: server.BaseHTTPRequestHandler):
        msg = f"The '{handler.command}' method is not supported for this resource"
        self.send_error_response(http.HTTPStatus.METHOD_NOT_ALLOWED, handler, msg)

    def send_bad_request_response(self, handler: server.BaseHTTPRequestHandler, msg: str):
        self.send_error_response(http.HTTPStatus.BAD_REQUEST, handler, msg)

    def send_unprocessable_entity_response(self, handler: server.BaseHTTPRequestHandler,
                                            errors: Mapping[str, str]):
        js = json.JSONEncoder(indent=4).encode(errors)
        self.send_error_response(http.HTTPStatus.UNPROCESSABLE_ENTITY, handler, js)

    def send_edit_conflict_response(self, handler: server.BaseHTTPRequestHandler):
        msg = "unable to update the record due to an edit conflict, please try again"
        self.send_error_response(http.HTTPStatus.CONFLICT, handler, msg)

    def send_rate_limit_exceeded_response(self, handler: server.BaseHTTPRequestHandler):
        msg = "rate limit exceeded"
        self.send_error_response(http.HTTPStatus.TOO_MANY_REQUESTS, handler, msg)

    def send_failed_validation_response(
            self,
            handler: server.BaseHTTPRequestHandler,
            errors: Mapping[str, str]
    ):
        self.send_error_response(http.HTTPStatus.UNPROCESSABLE_ENTITY, handler, repr(errors))
