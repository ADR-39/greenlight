from dataclasses import dataclass
import time


@dataclass
class Movie:
    id: int
    created_at: float
    title: str
    year: int
    # TODO: change to Runtime later on
    runtime: str
    genres: list[str]
    version: int
