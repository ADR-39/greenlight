from datetime import date
from pydantic import BaseModel, Field, PlainSerializer, field_serializer

from .runtime import Runtime


class Movie(BaseModel):
    id: int
    title: str
    year: int
    runtime: Runtime
    genres: list[str]
    version: int
