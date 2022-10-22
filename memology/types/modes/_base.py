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
    prev_state: GameState

    def __init__(
        self, players: List[str], broadcaster: WebSocketBroadcaster
    ) -> None:
        self.broadcaster = broadcaster
        self.state = GameState.STATE_NOT_STARTED
        self.prev_state = GameState.STATE_NOT_STARTED
        self.players = [Player(x) for x in players]

    def set_pack(self, pack):
        self.game_pack = pack

    @abstractmethod
    def add_player(self, uuid):
        pass

    @abstractmethod
    def remove_player(self, uuid):
        pass

    @abstractmethod
    def can_play(self) -> bool:
        pass

    @abstractmethod
    def get_data(self, uuid: str):
        pass

    def __str__(self):
        return self.mode_name

    @abstractmethod
    async def play(self):
        pass
