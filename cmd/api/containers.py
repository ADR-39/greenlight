from dependency_injector import containers, providers
import psycopg2

from core.data.movies import MoviesModel

from .errors import ErrorHandler
from .healthcheck import HealthcheckApi
from .helper_types import Application, Config
from .helpers import JsonHelper
from .movies import MoviesApi
from .servers import RequestHandlerInstanceMap


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    json_helper = providers.Singleton(JsonHelper)

    error_handler = providers.Singleton(
        ErrorHandler,
        json_helper=json_helper,
    )

    app = providers.Factory(
        Application,
        config=providers.Factory(
            Config,
            port=config.port,
            env=config.env,
        )
    )

    conn = providers.Singleton(
        psycopg2.connect,
        config.dsn,
    ).set_attributes(autocommit=True)

    movies_model = providers.Singleton(
        MoviesModel,
        conn=conn,
    )

    movies_api = providers.Singleton(
        MoviesApi,
        json_helper=json_helper,
        error_handler=error_handler,
        movies_model=movies_model,
    )

    healthcheck_api = providers.Singleton(HealthcheckApi, app=app)

    req_inst_map = providers.Singleton(
        RequestHandlerInstanceMap,
        movies_api,
        healthcheck_api,
    )
