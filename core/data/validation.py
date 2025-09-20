import re


EMAIL_RX = re.compile("^[a-zA-Z0-9.!#$%&'*+\\/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$")


class ValidationErrors:
    errors: dict[str, list[str]] = {}

    def add_error(self, key: str, message: str):
        if key not in self.errors:
            self.errors[key] = []
        self.errors[key].append(message)

    def __bool__(self):
        return bool(self.errors)
