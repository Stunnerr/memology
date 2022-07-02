import typing
import aiosqlite
from ..types.game import Game
from ..types.user import User

UUID = str

class State:
    online: typing.Dict[UUID, User] = {}
    games: typing.Dict[str, Game] = {}
    db: aiosqlite.Connection
    def __init__(self) -> None:
        pass
    