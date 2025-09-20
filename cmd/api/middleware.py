import logging
import functools
import threading
from http import server
from typing import Callable

from http_router import InvalidMethodError, NotFoundError
from pydantic import ValidationError
from token_bucket.storage import time
from psycopg2.errors import UniqueViolation

from .exceptions import RecordNotFoundError
from .helpers import JsonReadException
from .limiters import TrackingLimiter


logger = logging.getLogger(__name__)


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
        # TODO: use UserDuplicateEmailError with custom error message instead!
        except UniqueViolation as e:
            logger.info(e)
            self._error_handler.send_failed_validation_response(self, e.pgerror)
        except Exception as e:
            print(type(e))
            print(e)
            self._error_handler.send_internal_server_error_response(handler)

    return wrapper


def rate_limit(
        controller: Callable,
):
    limiter = None
    lock = threading.Lock()

    def clean_limiter_clients():
        while True:
            logger.info('starting rate limiter')
            if limiter:
                with lock:
                    for bucket in limiter.clients():
                        print(bucket)
                        delta = time.monotonic() - bucket.timestamp

                        if delta > 3 * 60:
                            limiter.remove_client(bucket.addr)

            time.sleep(60.)

    threading.Thread(target=clean_limiter_clients, daemon=True).start()

    @functools.wraps(controller)
    def wrapper(self, handler: server.BaseHTTPRequestHandler):
        with lock:
            nonlocal limiter
            limiter_opts = handler._app.config.limiter
            if not limiter and limiter_opts.enabled:
                limiter = TrackingLimiter(limiter_opts.rate, limiter_opts.burst)

            if limiter and not limiter.consume(handler.client_address[0]):
                return self._error_handler.send_rate_limit_exceeded_response(handler)

            return controller(self, handler)

    return wrapper
