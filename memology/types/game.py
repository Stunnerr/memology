import asyncio
import logging
import traceback
from typing import List
from memology.types.broadcaster import WebSocketBroadcaster

from memology.types.modes._base import BaseGameMode
from memology.types.modes.classic import GameMode
from memology.types.states import GameState
from memology.utils import load_pack


class Game:
    players: List[str]
    broadcaster = WebSocketBroadcaster()
    game: BaseGameMode
    game_task: asyncio.Task
    pack_id: int
    max_players: int
    password: str

    def __init__(self, pack_id: int = 1, max_players: int = 6, password: str = None) -> None:
        self.players = []
        self.pack_id = pack_id
        self.max_players = max_players

    def to_dict(self):
        return {
            "players": self.players,
            "mode": self.game.mode_name,
            "state": self.state,
        }

    async def add_player(self, uuid: str):
        self.players.append(uuid)
        await self.broadcaster.add_socket(uuid, None)
        if self.game:
            self.game.add_player(uuid)

    async def remove_player(self, uuid: str):
        self.players.remove(uuid)
        self.broadcaster.sockets.pop(uuid)
        if self.game:
            self.game.remove_player(uuid)

    @property
    def state(self):
        return 0 if not self.game else self.game.state

    async def play_game(self):
        try:
            await self.game.play()
        except:
            logging.exception(traceback.format_exc())

    async def play(self):
        self.game = GameMode(self.players, self.broadcaster, await load_pack(self.pack_id))
        c = self.game.can_play()
        if c:
            self.game_task = asyncio.create_task(self.play_game())
        return c

    def pause(self):
        if self.state != GameState.STATE_NOT_STARTED:
            self.game.pause()
            return True
        return False
