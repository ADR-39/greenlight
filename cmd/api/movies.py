from http import server
import http
import time
import json

from cmd.api.helpers import ProvidesJsonWriter, forbid_direct_instantiation
from core.data.movies import Movie

from .router import router


class MoviesApiMixin:

    def __init__(self):
        forbid_direct_instantiation(self, MoviesApiMixin)
        if not isinstance(self, ProvidesJsonWriter):
            raise TypeError("Host class must provide `JsonWriter`")

    @router.router('/v1/movies/{id}', methods=['GET'])
    def show_movie(self: ProvidesJsonWriter, handler: server.BaseHTTPRequestHandler):
        movie = Movie(id=1,
                      # TODO: avoid created_at json dump
                      created_at=time.time(),
                      title='Superman',
                      genres=['comedy', 'superhero'],
                      runtime='120m',
                      year=2025,
                      version=1)

        self.write_json(status=http.HTTPStatus.OK,
                        data=vars(movie),
                        handler=handler,
                        headers={})

    @router.router('/v1/movies', methods=['GET'])
    def list_movies(self, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.end_headers()
        handler.wfile.write(b"Not Implemented")

    @router.router('/v1/movies', methods=['POST'])
    def create_movie(self, handler: server.BaseHTTPRequestHandler):
        handler.send_response(200, "OK")
        handler.end_headers()
        handler.wfile.write(b"Not Implemented")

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
