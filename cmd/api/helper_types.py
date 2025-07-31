from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    port: int
    env: str


@dataclass(frozen=True)
class Application:
    config: Config


