from datetime import datetime
import psycopg2
from pydantic import BaseModel, Field, ValidationError, field_serializer
import bcrypt

from cmd.api.exceptions import HttpError, RecordNotFoundError

from .validation import EMAIL_RX, ValidationErrors


class UserDuplicateEmailError(HttpError): ...


class Password(BaseModel):
    plaintext: str | None = Field(None)
    hash: bytes

    @classmethod
    def from_plaintext(cls, plaintext: str):
        """Password factory that computes the hash value via bcrypt from plaintext."""
        hash = bcrypt.hashpw(plaintext.encode(), bcrypt.gensalt())
        return Password(plaintext=plaintext, hash=hash)

    def matches(self, plaintext: str):
        return bcrypt.checkpw(plaintext.encode(), self.hash)


class User(BaseModel):
    id: int | None = Field(None)
    created_at: datetime = Field(datetime.now())
    name: str
    email: str
    password: Password = Field(..., exclude=True)
    activated: bool = Field(False)
    version: int = Field(1, exclude=True)

    @field_serializer('created_at')
    def serialize_created_at(self, created_at: datetime, _info):
        return str(created_at)


class _UserValidation:
    def __init__(self):
        self.errors = ValidationErrors()

    def validate_name(self, name: str):
        if not name:
            self.errors.add_error('name', 'must be provided')
        if len(name) > 500:
            self.errors.add_error('name', 'name must not be more than 500 bytes long')

    def validate_email(self, email: str):
        if not email:
            self.errors.add_error('email', 'must be provided')
        if not EMAIL_RX.match(email):
            self.errors.add_error('email', 'must be a valid email address')

    def validate_password(self, password: str):
        if not password:
            self.errors.add_error('password', 'must be provided')
        if len(password) < 8:
            self.errors.add_error('password', 'must be at least 8 bytes long')
        if len(password) > 72:
            self.errors.add_error('password', 'must not be more than 72 bytes long')


class UserModel:

    def __init__(self, conn: psycopg2.extensions.connection):
        self._conn = conn

    def insert(self, user: User):
        with self._conn.cursor() as curs:
            curs.execute("""
                INSERT INTO users (name, email, password_hash, activated)
                VALUES (%s, %s, %s, %s)
                RETURNING id, created_at, version
            """, (user.name, user.email, user.password.hash, user.activated))
            if m := curs.fetchone():
                (user.id, user.created_at, user.version) = m

    def get_by_email(self, email: str):
        with self._conn.cursor() as curs:
            keys = ('id', 'created_at', 'name', 'email', 'password_hash', 'activated', 'version')
            curs.execute(f"""
                SELECT {', '.join(keys)} FROM users
                WHERE email = %s
            """, (email,))
            m = curs.fetchone()
            if not m:
                raise RecordNotFoundError

            user_data = dict(zip(keys, m))
            user = User.model_construct(**user_data)

            return user

    def update(self, user: User):
        with self._conn.cursor() as curs:
            curs.execute(f"""
                UPDATE users
                SET name = $1,
                    email = $2,
                    password_hash = $3,
                    activated = $4,
                    version = version+1
                WHERE id = $5 AND version = $6
                RETURNING version
            """, (user.name, user.email, user.password.hash, user.activated,
                  user.id, user.version))
            m = curs.fetchone()
            if not m:
                raise RecordNotFoundError()

            user.version = m[0]
