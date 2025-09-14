import http
import json
import re
from datetime import date
from http import server
from urllib.parse import ParseResult, parse_qs, urlparse

import psycopg2
from core.data.movies import (Movie, MovieUpdate, MoviesModel, PaginationFilters,
                              PaginationMetadata, RecordNotFoundError)

from .errors import ErrorHandler
from .helpers import (JsonHelper, JsonReadException, ParamExtractor,
                      PathParamExtractorStrategy, QueryParamExtractorStrategy)
from .router import router


class MoviesApi:
    MOVIES_ID_PAT = re.compile(r'/v1/movies/(?P<id>\d+)')

    def __init__(
            self,
            json_helper: JsonHelper,
            error_handler: ErrorHandler,
            movies_model: MoviesModel,
    ):
        self._json_helper = json_helper
        self._error_handler = error_handler
        self._movies_model = movies_model;

    @router.router(MOVIES_ID_PAT, methods=['GET'])
    def show_movie(self, handler: server.BaseHTTPRequestHandler):
        p = ParamExtractor(
            PathParamExtractorStrategy(handler.path, self.MOVIES_ID_PAT)
        )
        id = p.read_int('id')
        movie = self._movies_model.get(id)

        self._json_helper.write_json(
            status=http.HTTPStatus.OK,
            data={"movie": movie and movie.model_dump()},
            handler=handler,
            headers={})

    @router.router(re.compile(r'/v1/movies\?.*'), methods=['GET'])
    def list_movies(self, handler: server.BaseHTTPRequestHandler):
        class Input(PaginationFilters):
            title: str
            genres: list[str]

        q = ParamExtractor(
            QueryParamExtractorStrategy(handler.path)
        )
        v = Input(
            title=q.read_str('title'),
            genres=q.read_csv('genres'),
            page_size=q.read_int('page_size', 10),
            page=q.read_int('page', 0),
            sort=q.read_str('sort', 'id'),
            sort_safe_list=['id', 'title', 'year', 'runtime',
                            '-id', '-title', '-year', '-runtime'],
        )

        movies, metadata = self._movies_model.get_all(v.title, v.genres, v)

        self._json_helper.write_json(
            status=http.HTTPStatus.OK,
            data={
                'movies': [m.model_dump() for m in movies],
                'metadata': metadata.model_dump(),
            },
            headers={},
            handler=handler,
        )

    @router.router('/v1/movies', methods=['POST'])
    def create_movie(self, handler: server.BaseHTTPRequestHandler):
        try:
            input = self._json_helper.read_json(handler)
            movie = Movie(**input)
            self._movies_model.insert(movie)

            self._json_helper.write_json(
                status=http.HTTPStatus.OK,
                data={
                    "movie": movie.model_dump(include={'id', 'created_at', 'version'})
                },
                handler=handler,
                headers={"Location": f"/v1/movies/{movie.id}"}
            )

        except JsonReadException as e:
            self._error_handler.send_error_response(e.status, handler, e.msg)
        except BaseException as e:
            print(type(e))
            print(e)
            self._error_handler.send_internal_server_error_response(handler)

    @router.router(MOVIES_ID_PAT, methods=['PATCH'])
    def update_movie(self, handler: server.BaseHTTPRequestHandler):
        p = ParamExtractor(
            PathParamExtractorStrategy(handler.path, self.MOVIES_ID_PAT)
        )
        id = p.read_int('id')
        input = self._json_helper.read_json(handler)
        movie = MovieUpdate(**input)

        movie_db = self._movies_model.get(id)
        if not movie_db:
            raise RecordNotFoundError()

        movie_copy = movie_db.model_copy(
            update=movie.model_dump(exclude_none=True)
        )

        self._movies_model.update(movie_copy)

        self._json_helper.write_json(
            status=http.HTTPStatus.OK,
            data={
                "movie": movie_copy.model_dump(),
            },
            handler=handler,
            headers={},
        )

    @router.router('/v1/movies/{id}', methods=['DELETE'])
    def delete_movie(self, handler: server.BaseHTTPRequestHandler):
        p = ParamExtractor(
            PathParamExtractorStrategy(handler.path, self.MOVIES_ID_PAT)
        )
        id = p.read_int('id')
        self._movies_model.delete(id)

        self._json_helper.write_json(
            status=http.HTTPStatus.OK,
            data={
                'message': "movie successfully deleted",
            },
            headers={},
            handler=handler,
        )
