from http import server
import http
from datetime import date
import json

import psycopg2

from .errors import ErrorHandler
from .helpers import JsonHelper, JsonReadException
from core.data.movies import Movie

from .router import router


class MoviesApi:

    def __init__(
            self,
            json_helper: JsonHelper,
            error_handler: ErrorHandler,
            conn: psycopg2.extensions.connection,
    ):
        self._json_helper = json_helper
        self._error_handler = error_handler
        self._conn = conn;

    @router.router('/v1/movies/{id}', methods=['GET'])
    def show_movie(self, handler: server.BaseHTTPRequestHandler):
        movie = Movie(id=1,
                      # TODO: avoid created_at json dump
                      title='Superman',
                      genres=['comedy', 'superhero'],
                      runtime='120m',
                      year=2025,
                      version=1)

        self._json_helper.write_json(
            status=http.HTTPStatus.OK,
            data=movie.model_dump(),
            handler=handler,
            headers={})

    @router.router('/v1/movies', methods=['GET'])
    def list_movies(self, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.end_headers()
        handler.wfile.write(b"Not Implemented")

    @router.router('/v1/movies', methods=['POST'])
    def create_movie(self, handler: server.BaseHTTPRequestHandler):
        try:
            input = self._json_helper.read_json(handler)
            movie = Movie(**input)

            self._json_helper.write_json(
                status=http.HTTPStatus.OK,
                data={"movie": movie.model_dump()},
                handler=handler,
                headers={"Location": f"/v1/movies/{movie['id']}"}
            )

        except JsonReadException as e:
            self._error_handler.send_error_response(e.status, handler, e.msg)
        except BaseException as e:
            print(e)
            self._error_handler.send_internal_server_error_response(handler)

    @router.router('/v1/movies/{id}', methods=['PATCH'])
    def update_movie(self, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.end_headers()
        handler.wfile.write(b"Not Implemented")

    @router.router('/v1/movies/{id}', methods=['DELETE'])
    def delete_movie(self, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.end_headers()
        handler.wfile.write(b"Not Implemented")
