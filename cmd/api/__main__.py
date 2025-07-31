#!/usr/bin/env python3

from http import server
from dataclasses import dataclass
from http_router import Router
import argparse
import logging
import sys

from cmd.api.helpers import JsonWriterMixin
from cmd.api.movies import MoviesApiMixin
from .healthcheck import HealthcheckApi
from .helper_types import Application, Config
from .router import router


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()


class GreenlightApplication(Application, HealthcheckApi, MoviesApiMixin, JsonWriterMixin):
    pass


class GreenlightHttpRequestHandler(server.BaseHTTPRequestHandler):
    """The custom greenlight implemenation of BaseHTTPRequestHandler"""

    def __init__(self, app: GreenlightApplication, *args):
        self.app = app
        super().__init__(*args) # NOTE: delay after app assignment

    def handle_request(self):
        fn = router(self.path, method=self.command)
        if fn.target:
            fn.target(self.app, self)

    # support all required http methods
    def do_GET(self):    self.handle_request()
    def do_POST(self):   self.handle_request()
    def do_PUT(self):    self.handle_request()
    def do_PATCH(self):  self.handle_request()
    def do_DELETE(self): self.handle_request()
    def do_HEAD(self):   self.handle_request()

    @classmethod
    def base_factory(cls, app: GreenlightApplication):
        def fn(*args):
            return cls(app, *args)

        return fn


def main():
    argparser = argparse.ArgumentParser(prog='greenlight',
                                        description="Greenlight server port to Python")
    argparser.add_argument('--port', type=int, default=4000, help="API server port")
    argparser.add_argument('--env', type=str, default='development',
                           help="Environment (staging|development|production)",
                           choices=['staging', 'development', 'production'])
    args = argparser.parse_args(sys.argv[1:])

    app = GreenlightApplication(config=Config(**vars(args)))

    srv = server.HTTPServer(('', 4000), GreenlightHttpRequestHandler.base_factory(app))
    srv.serve_forever()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Shutting down greenlight server..")
