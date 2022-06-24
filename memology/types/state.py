import typing
from uuid import UUID

class State:
    online: typing.Dict[UUID, str]
    games: typing.Dict[str, str]
    def __init__(self) -> None:
        pass
    