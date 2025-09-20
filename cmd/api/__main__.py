#!/usr/bin/env python3
import argparse
import logging
import sys
from http import server
from typing import Mapping
from dependency_injector.wiring import Provide, inject
from dotenv import load_dotenv

from .containers import Container
from .servers import GreenlightHttpRequestHandler


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()


@inject
def main(
        app=Provide[Container.app],
        req_inst_map=Provide[Container.req_inst_map],
        error_handler=Provide[Container.error_handler],
):
    srv = server.HTTPServer(
        ('', 4000),
        GreenlightHttpRequestHandler.base_factory(app, req_inst_map, error_handler),
    )
    srv.serve_forever()


def parse_args():
    argparser = argparse.ArgumentParser(prog='greenlight',
                                        description="Greenlight server port to Python")
    argparser.add_argument('--port', type=int, default=4000, help="API server port")
    argparser.add_argument('--env', type=str, default='development',
                        help="Environment (staging|development|production)",
                        choices=['staging', 'development', 'production'])

    limiter_grp = argparser.add_argument_group('limiter', 'Rate limiting options')
    limiter_grp.add_argument('--limiter-rps', type=int, default=2, dest='limiter_rate',
                             help="Rate limiter maximum requests per second")
    limiter_grp.add_argument('--limiter-burst', type=int, default=4, dest='limiter_burst',
                             help="Rate limiter maximum burst")
    limiter_grp.add_argument('--limiter-enabled', action='store_true', default=True,
                             dest='limiter_enabled', help="Enable rate limiter")

    args = argparser.parse_args(sys.argv[1:])
    return args


def setup_container(*, config: Mapping):
    container = Container()
    container.config.from_value(config)
    container.config.dsn.from_env('GREENLIGHTPY_DB_DSN')
    container.wire(modules=[
        sys.modules[__name__],
        '.middleware',
    ])

    return container


if __name__ == '__main__':
    try:
        load_dotenv('.env')
        args = parse_args()
        container = setup_container(config=vars(args))
        main()
    except KeyboardInterrupt:
        logger.info("Shutting down greenlight server..")
