import functools
from http import server
from typing import Callable

from dependency_injector.wiring import Provide, inject
from pydantic import ValidationError

from .exceptions import HttpError, RecordNotFoundError
from .errors import ErrorHandler


@inject
def handle_http_error(
        controller: Callable,
        error_handler: ErrorHandler=Provide['error_handler']
):
    @functools.wraps(controller)
    def wrapper(self, handler: server.BaseHTTPRequestHandler):
        try:
            controller(self, handler)
        except RecordNotFoundError as e:
            error_handler.send_not_found_response(handler)
        except ValidationError as e:
            msg = e.errors()[0]['msg']
            error_handler.send_bad_request_response(handler, msg=msg)
        except Exception as e:
            print(type(e))
            print(e)
            error_handler.send_internal_server_error_response(handler)

    return wrapper
