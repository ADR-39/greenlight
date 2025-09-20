import psycopg2
from cmd.api.users import UsersApi
from core.data.movies import MoviesModel
from dependency_injector import containers, providers

from core.data.users import UserModel

from .errors import ErrorHandler
from .healthcheck import HealthcheckApi
from .helper_types import Application, Config, LimiterOptions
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
            limiter=providers.Factory(
                LimiterOptions,
                rate=config.limiter_rate,
                burst=config.limiter_burst,
                enabled=config.limiter_enabled,
            ),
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

    user_model = providers.Singleton(
        UserModel,
        conn=conn,
    )

    movies_api = providers.Singleton(
        MoviesApi,
        json_helper=json_helper,
        error_handler=error_handler,
        movies_model=movies_model,
    )

    users_api = providers.Singleton(
        UsersApi,
        json_helper=json_helper,
        error_handler=error_handler,
        user_model=user_model,
    )

    healthcheck_api = providers.Singleton(HealthcheckApi, app=app)

    req_inst_map = providers.Singleton(
        RequestHandlerInstanceMap,
        movies_api,
        healthcheck_api,
        users_api,
    )
