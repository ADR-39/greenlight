from typing import Annotated
from pydantic import PlainSerializer


type Runtime = Annotated[
    int,
    PlainSerializer(lambda x: f'{x} mins', return_type=str, when_used='json')
]
