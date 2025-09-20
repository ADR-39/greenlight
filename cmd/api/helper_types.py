from dataclasses import dataclass


@dataclass(frozen=True)
class LimiterOptions:
    rate: int
    burst: int
    enabled: bool


@dataclass(frozen=True)
class Config:
    port: int
    env: str
    limiter: LimiterOptions


@dataclass(frozen=True)
class Application:
    config: Config


