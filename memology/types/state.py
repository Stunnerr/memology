import typing
import aiosqlite
from .game import Game
from .user import User

UUID = str

class GlobalState:
    online: typing.Dict[UUID, User] = {}
    games: typing.Dict[str, Game] = {}
    db: aiosqlite.Connection
    def __init__(self) -> None:
        pass
    