import typing
import aiosqlite

UUID = str

if typing.TYPE_CHECKING:
    from memology.types.user import User
    from memology.types.pack import Pack
    from memology.types.game import Game


class GlobalState:
    online: typing.Dict[UUID, "User"] = {}
    packs: typing.Dict[int, "Pack"] = {}
    games: typing.Dict[str, "Game"] = {}
    db: aiosqlite.Connection

    def __init__(self) -> None:
        pass
