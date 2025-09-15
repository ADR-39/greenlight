import inspect
from collections.abc import Callable
from http import server
from typing import Any, Dict
from http_router import InvalidMethodError, NotFoundError, Router

from cmd.api.errors import ErrorHandler
from cmd.api.middleware import handle_http_error

from .helper_types import Application
from .router import router


class RequestHandlerInstanceMap:

    def __init__(self, *api_services):
        self._api_services = api_services;
        self._method_to_instance_map: Dict[Callable, type] = {}

        self._build_method_to_instance_map()

    def _build_method_to_instance_map(self):
        """
        Automatically builds the mapping from an unbound method (as returned by http_router)
        to its corresponding service instance by introspecting the injected services
        and the global router's registered routes.
        """
        router_known_targets = {route.target for route in router.routes()}

        for instance in self._api_services:
            for _name, member in inspect.getmembers(instance.__class__, inspect.isfunction):
                if member in router_known_targets:
                    self._method_to_instance_map[member] = instance

    def get(self, method: Callable):
        return self._method_to_instance_map.get(method)


class GreenlightHttpRequestHandler(server.BaseHTTPRequestHandler):
    """The custom greenlight implemenation of BaseHTTPRequestHandler"""

    def __init__(
            self,
            app: Application,
            req_inst_map: RequestHandlerInstanceMap,
            error_handler: ErrorHandler,
            *args,
    ):
        self._app = app
        self._req_inst_map = req_inst_map
        self._error_handler = error_handler
        super().__init__(*args) # NOTE: delay after app assignment


    def handle_request(self):
        try:
            match = router(self.path, method=self.command)
            fn = match.target
            if not fn:
                return

            inst = self._req_inst_map.get(fn)
            if not inst:
                return

            handle_http_error(fn)(inst, self)
        except NotFoundError:
            self._error_handler.send_not_found_response(self)
        except InvalidMethodError:
            self._error_handler.send_method_not_allowed_response(self)

    # support all required http methods
    def do_GET(self):    self.handle_request()
    def do_POST(self):   self.handle_request()
    def do_PUT(self):    self.handle_request()
    def do_PATCH(self):  self.handle_request()
    def do_DELETE(self): self.handle_request()
    def do_HEAD(self):   self.handle_request()

    @classmethod
    def base_factory(
            cls,
            app: Application,
            req_inst_map: RequestHandlerInstanceMap,
            error_handler: ErrorHandler,
    ):
        def fn(*args):
            return cls(app, req_inst_map, error_handler, *args)

        return fn
