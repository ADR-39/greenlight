#!/usr/bin/env python3

from http import server
from dataclasses import dataclass
import http_router
import argparse
import logging
import sys

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()


@dataclass(frozen=True)
class Config:
    port: int
    env: str

@dataclass(frozen=True)
class Application:
    config: Config

class GreenlightHttpRequestHandler(server.BaseHTTPRequestHandler):
    """The custom greenlight implemenation of BaseHTTPRequestHandler"""

    def do_GET(self):
        logger.info(f"Client Addr: {self.client_address}")
        self.send_response(200, "OK")
        self.send_header("Content-Type", "plain/text")
        self.end_headers()
        self.wfile.write(b"greenlight works\n")

def main():
    argparser = argparse.ArgumentParser(prog='greenlight',
                                        description="Greenlight server port to Python")
    argparser.add_argument('--port', type=int, default=4000, help="API server port")
    argparser.add_argument('--env', type=str, default='development',
                           help="Environment (staging|development|production)",
                           choices=['staging', 'development', 'production'])
    args = argparser.parse_args(sys.argv[1:])

    app = Application(config=Config(**vars(args)))

    srv = server.HTTPServer(('', 4000), GreenlightHttpRequestHandler)
    srv.serve_forever()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Shutting down greenlight server..")
