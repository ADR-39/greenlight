from datetime import date, datetime
import math
from typing import Self
import psycopg2
from pydantic import (BaseModel, Field, PlainSerializer, field_serializer,
                      field_validator, model_validator)

from cmd.api.exceptions import RecordNotFoundError

from .runtime import Runtime


class ValidationErrors:
    errors: dict[str, list[str]] = {}

    def add_error(self, key: str, message: str):
        if key not in self.errors:
            self.errors[key] = []
        self.errors[key].append(message)

    def __bool__(self):
        return bool(self.errors)


class _MovieValidator:

    def __init__(self):
        self.errors = ValidationErrors()

    def validate_title(self, title: str):
        if not title:
            self.errors.add_error("title", "must be provided")
        if len(title) > 500:
            self.errors.add_error("title", "must not be more than 500 bytes long")

    def validate_year(self, year: int):
        if not year:
            self.errors.add_error("year", "must be provided")
        if year < 1888:
            self.errors.add_error("year", "must be greater than 1888")
        if year > date.today().year:
            self.errors.add_error("year", "must not be in the future")

    def validate_genres(self, genres: list[str]):
        if not genres:
            self.errors.add_error("genres", "must be provided")
        if len(genres) < 1:
            self.errors.add_error("genres", "must contain at least 1 genre")
        if len(genres) > 5:
            self.errors.add_error("genres", "must not contain more than 5 genres")
        if len(set(genres)) != len(genres):
            self.errors.add_error("genres", "must not contain duplicate values")


class MovieUpdate(BaseModel):
    title: str | None = Field(None)
    year: int | None = Field(None)
    runtime: Runtime | None = Field(None)
    genres: list[str] | None = Field(None)

    @model_validator(mode='after')
    def validate_model(self) -> Self:
        validator = _MovieValidator()

        if self.title: validator.validate_title(self.title)
        if self.year: validator.validate_year(self.year)
        if self.genres: validator.validate_genres(self.genres)

        if validator.errors:
            raise ValueError(validator.errors)

        return self


class Movie(BaseModel):
    id: int | None = Field(None)
    created_at: datetime | None = Field(None)
    title: str
    year: int
    runtime: Runtime
    genres: list[str]
    version: int = Field(1)


    @field_serializer('created_at')
    def serialize_created_at(self, created_at: datetime, _info):
        return str(created_at)

    @model_validator(mode='after')
    def validate_model(self) -> Self:
        validator = _MovieValidator()

        validator.validate_title(self.title)
        validator.validate_year(self.year)
        validator.validate_genres(self.genres)

        if validator.errors:
            raise ValueError(validator.errors.errors)

        return self


class PaginationFilters(BaseModel):
    page_size: int
    page: int
    sort: str
    sort_safe_list: list[str]

    class _Validator:
        def __init__(self):
            self.errors = ValidationErrors()

        def validate_page_size(self, page_size: int):
            if not 0 <= page_size < 11:
                self.errors.add_error('page_size', 'must be integer in range [0, 10].')

        def validate_page(self, page: int):
            if page <= 0:
                self.errors.add_error('page', 'must be positive integer.')

        def validate_sort(self, offset: str, sort_safe_list: list[str]):
            if not offset in sort_safe_list:
                self.errors.add_error('sort', 'invalid sort value.')


    @model_validator(mode='after')
    def validate_model(self) -> Self:
        validator = self._Validator()

        validator.validate_page_size(self.page_size)
        validator.validate_page(self.page)
        validator.validate_sort(self.sort, self.sort_safe_list)

        if validator.errors:
            raise ValueError(validator.errors.errors)

        return self

    @property
    def limit(self): return self.page_size

    @property
    def offset(self): return (self.page - 1) * self.page_size


class PaginationMetadata(BaseModel):
    current_page: int
    page_size: int
    first_page: int
    last_page: int | None = Field(None)
    total_records: int

    def model_post_init(self, __context=None):
        self.last_page = int(math.ceil(self.total_records / self.page_size))


class MoviesModel:
    def __init__(self, conn: psycopg2.extensions.connection):
        self._conn = conn

    def insert(self, movie: Movie):
        with self._conn.cursor() as curs:
            curs.execute("""
                INSERT INTO movies(title, year, runtime, genres)
                VALUES (%s, %s, %s, %s)
                RETURNING id, created_at, version
            """, (movie.title, movie.year, movie.runtime, movie.genres))
            if not (m := curs.fetchone()):
                return None

            (movie.id, movie.created_at, movie.version) = m

    def get(self, id: int):
        with self._conn.cursor() as curs:
            keys = ('id', 'created_at', 'title', 'year', 'runtime', 'genres', 'version')
            curs.execute(f"""
                SELECT {', '.join(keys)}
                from movies
                WHERE id = %s
            """, (id,))
            if not (m := curs.fetchone()):
                raise RecordNotFoundError()

            kwargs = {
                k: v
                for k, v in zip(keys, m)
            }
            movie = Movie.model_construct(**kwargs)

            return movie

    def get_all(self, title: str, genres: list[str], filters: PaginationFilters):
        with self._conn.cursor() as curs:
            keys = ('id', 'created_at', 'title', 'year', 'runtime', 'genres', 'version')
            curs.execute(f"""
                SELECT count(*) OVER(), {', '.join(keys)} from movies
                WHERE (to_tsvector('simple', title) @@ to_tsquery('simple', %s) OR %s = '')
                    AND (genres @> %s OR %s = '{{}}')
                LIMIT %s OFFSET %s;
            """, (title, title, genres, genres, filters.limit, filters.offset))
            res = curs.fetchall()
            movies = [Movie.model_construct(**dict(zip(keys, m[1:])))
                      for m in res]
            metadata = PaginationMetadata(
                current_page=filters.page,
                page_size=filters.page_size,
                first_page=1,
                total_records=res[0][0] if res else 0,
            )

            return movies, metadata

    def update(self, movie: Movie):
        with self._conn.cursor() as curs:
            curs.execute(f"""
                UPDATE movies
                SET
                    title = %s,
                    year = %s,
                    runtime = %s,
                    genres = %s,
                    version = version + 1
                WHERE id = %s AND version = %s
                RETURNING VERSION;
            """, (
                movie.title,
                movie.year,
                movie.runtime,
                movie.genres,
                movie.id,
                movie.version,
            ))
            v = curs.fetchone()
            if not v:
                raise RecordNotFoundError()

            movie.version = v[0]

    def delete(self, id: int):
        if id < 1: raise RecordNotFoundError()

        with self._conn.cursor() as curs:
            curs.execute(f"""
                DELETE FROM movies
                WHERE id = %s
            """, (id,))

            if not curs.rowcount:
                raise RecordNotFoundError()
