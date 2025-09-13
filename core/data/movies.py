from datetime import date
from typing import Self
from pydantic import (BaseModel, Field, PlainSerializer, field_serializer,
                      field_validator, model_validator)

from .helpers import make_field_value_error_raiser
from .runtime import Runtime


class ValidationErrors:
    errors: dict[str, list[str]] = {}

    def add_error(self, key: str, message: str):
        if key not in self.errors:
            self.errors[key] = []
        self.errors[key].append(message)

    def __bool__(self):
        return bool(self.errors)

class Movie(BaseModel):
    id: int | None
    title: str
    year: int
    runtime: Runtime
    genres: list[str]
    version: int = Field(1)

    class _Validator:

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


    @model_validator(mode='after')
    def validate_model(self) -> Self:
        validator = self._Validator()

        validator.validate_title(self.title)
        validator.validate_year(self.year)
        validator.validate_genres(self.genres)

        if validator.errors:
            raise ValueError(validator.errors)

        return self
