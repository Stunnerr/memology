import asyncio
from typing import List
from memology.types.broadcaster import WebSocketBroadcaster

from memology.types.modes._base import BaseGameMode
from memology.types.modes.classic import GameMode

class Game:
    players: List[str]
    broadcaster = WebSocketBroadcaster()
    game: BaseGameMode
    packname: str

    def __init__(self) -> None:
        self.game = GameMode()
    
    def add_player(self, uuid):
        self.players.append(uuid)
        self.broadcaster.sockets[uuid] = None

    @property
    def state(self):
        return 0 if not self.game else self.game.state

    def play(self) -> None:
        asyncio.get_event_loop().create_task(self.game.play())
    