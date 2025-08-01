import http
from http import server
import json
from typing import Mapping
from cmd.api.helpers import ProvidesJsonMixin

def send_error_response(app,
                        status: http.HTTPStatus,
                        handler: server.BaseHTTPRequestHandler,
                        msg: str):
    res = {"error": msg}
    app.write_json(status=status, data=res, headers={}, handler=handler)

def send_not_found_response(app, handler: server.BaseHTTPRequestHandler):
    msg = "the requested resource could not be found"
    send_error_response(app, http.HTTPStatus.NOT_FOUND, handler, msg)

def send_internal_server_error_response(app, handler: server.BaseHTTPRequestHandler):
    msg = "the server encountered a problem and could not process your request"
    send_error_response(app, http.HTTPStatus.INTERNAL_SERVER_ERROR, handler, msg)

def send_method_not_allowed_response(app, handler: server.BaseHTTPRequestHandler):
    msg = f"The '{handler.command}' method is not supported for this resource"
    send_error_response(app, http.HTTPStatus.METHOD_NOT_ALLOWED, handler, msg)

def send_bad_request_response(app, handler: server.BaseHTTPRequestHandler, msg: str):
    send_error_response(app, http.HTTPStatus.BAD_REQUEST, handler, msg)

def send_unprocessable_entity_response(app, handler: server.BaseHTTPRequestHandler,
                                        errors: Mapping[str, str]):
    js = json.JSONEncoder(indent=4).encode(errors)
    send_error_response(app, http.HTTPStatus.UNPROCESSABLE_ENTITY, handler, js)

def send_edit_conflict_response(app, handler: server.BaseHTTPRequestHandler):
    msg = "unable to update the record due to an edit conflict, please try again"
    send_error_response(app, http.HTTPStatus.CONFLICT, handler, msg)

def send_rate_limit_exceeded_response(app, handler: server.BaseHTTPRequestHandler):
    msg = "rate limit exceeded"
    send_error_response(app, http.HTTPStatus.TOO_MANY_REQUESTS, handler, msg)
