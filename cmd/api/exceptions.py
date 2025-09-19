import http


class HttpError(RuntimeError): ...


class RecordNotFoundError(HttpError): ...


class JsonReadException(HttpError):
    def __init__(self, msg: str, /, status=http.HTTPStatus.BAD_REQUEST):
        super().__init__(msg, status)
        self.status = status
        self.msg = msg
