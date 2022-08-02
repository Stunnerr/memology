from abc import ABC, abstractmethod
from typing import List

from memology.types.broadcaster import WebSocketBroadcaster
from memology.types.pack import Pack
from memology.types.states import GameState
from memology.types.user import Player


class BaseGameMode(ABC):
    mode_name: str
    game_pack: Pack
    players: List[Player]
    broadcaster: WebSocketBroadcaster
    state: GameState

    def __init__(
        self, players: List[str], broadcaster: WebSocketBroadcaster, pack: str
    ) -> None:
        self.broadcaster = broadcaster
        self.players = [Player(x) for x in players]
        self.game_pack = pack

    def __str__(self):
        return self.mode_name

    @abstractmethod
    async def play(self):
        pass
