import http
import re
from http import server

from core.data.users import Password, User, UserModel

from .errors import ErrorHandler
from .helpers import (JsonHelper, ParamExtractor, PathParamExtractorStrategy,
                      QueryParamExtractorStrategy)
from .servers import router


class UsersApi:

    def __init__(
            self,
            json_helper: JsonHelper,
            error_handler: ErrorHandler,
            user_model: UserModel,
    ):
        self._json_helper = json_helper
        self._error_handler = error_handler
        self._user_model = user_model;

    @router.router('/v1/users', methods=['POST'])
    def register_user(self, handler: server.BaseHTTPRequestHandler):
        user_data = self._json_helper.read_json(handler)
        password = Password.from_plaintext(user_data['password'])
        del user_data['password']

        user = User(**user_data, password=password)
        self._user_model.insert(user)

        self._json_helper.write_json(
            status=http.HTTPStatus.OK,
            data={
                "user": user.model_dump(),
            },
            handler=handler,
            headers={},
        )

