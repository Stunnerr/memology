import typing
import aiosqlite

UUID = str

class State:
    online: typing.Dict[UUID, str] = {}
    games: typing.Dict[str, str] = {}
    db: aiosqlite.Connection
    def __init__(self) -> None:
        pass
    