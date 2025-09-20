import functools
from http import server
from typing import Callable

from http_router import InvalidMethodError, NotFoundError
from pydantic import ValidationError
from token_bucket import Limiter, MemoryStorage

from .exceptions import RecordNotFoundError
from .helpers import JsonReadException


def handle_http_error(
        controller: Callable,
):
    @functools.wraps(controller)
    def wrapper(self, handler: server.BaseHTTPRequestHandler):
        try:
            controller(self, handler)
        except JsonReadException as e:
            self._error_handler.send_error_response(e.status, handler, e.msg)
        except RecordNotFoundError as e:
            self._error_handler.send_not_found_response(handler)
        except ValidationError as e:
            msg = e.errors()[0]['msg']
            self._error_handler.send_bad_request_response(handler, msg=msg)
        except NotFoundError:
            self._error_handler.send_not_found_response(self)
        except InvalidMethodError:
            self._error_handler.send_method_not_allowed_response(self)
        except Exception as e:
            print(type(e))
            print(e)
            self._error_handler.send_internal_server_error_response(handler)

    return wrapper


def rate_limit(
        controller: Callable,
):
    # TODO use flags?
    limiter = Limiter(.5, 4, MemoryStorage())

    # TODO use mutliprocessing to branch out a cleaner process for every n seconds

    @functools.wraps(controller)
    def wrapper(self, handler: server.BaseHTTPRequestHandler):
        if not limiter.consume(handler.client_address[0]):
            return self._error_handler.send_rate_limit_exceeded_response(handler)

        return controller(self, handler)

    return wrapper
