import typing
import aiosqlite

UUID = str


class GlobalState:
    online: typing.Dict[UUID, "User"] = {}
    packs: typing.Dict[int, "Pack"] = {}
    games: typing.Dict[str, "Game"] = {}
    db: aiosqlite.Connection

    def __init__(self) -> None:
        pass
