#!/usr/bin/env python3

from http import server
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger()


class GreenlightHttpRequestHandler(server.BaseHTTPRequestHandler):
    """The custom greenlight implemenation of BaseHTTPRequestHandler"""

    def do_GET(self):
        log.info(f"Client Addr: {self.client_address}")
        self.send_response(200, "OK")
        self.send_header("Content-Type", "plain/text")
        self.end_headers()
        self.wfile.write(b"greenlight works\n")


def main():
    srv = server.HTTPServer(('', 4000), GreenlightHttpRequestHandler)
    srv.serve_forever()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        log.info("Shutting down greenlight server..")
