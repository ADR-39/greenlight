from datetime import datetime
from pydantic import BaseModel, Field, PlainSerializer, field_serializer

from .runtime import Runtime


class Movie(BaseModel):
    id: int
    created_at: datetime = Field(default_factory=datetime.now, exclude=True)
    title: str
    year: int
    runtime: Runtime
    genres: list[str]
    version: int
