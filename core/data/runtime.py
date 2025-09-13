import re
from typing import Annotated
from pydantic import PlainSerializer, PlainValidator


class InvalidRuntimeFormat(ValueError):
    pass

def validate_runtime(input: str) -> str:
    pat = re.compile(r"""
        (?P<num>\d+)     # the numeric part
        (?P<decl>\w+)    # the declarative part
    """, re.X)
    match = pat.match(input)
    if not match:
        raise InvalidRuntimeFormat('Invalid runtime format')

    return match.group(1)


type Runtime = Annotated[
    int,
    PlainSerializer(lambda x: f'{x} mins', return_type=str),
    PlainValidator(validate_runtime),
]
