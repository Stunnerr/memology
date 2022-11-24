import asyncio
from copy import deepcopy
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
    game: BaseGameMode = None
    game_task: asyncio.Task
    pack_id: int
    max_players: int
    password: str

    def __init__(self, max_players: int = 6, password: str = None) -> None:
        self.players = []
        self.max_players = max_players
        self.password = password
        self.game = GameMode(self.players, self.broadcaster)

    def to_dict(self):
        return {
            "players": self.players,
            "mode": "classic",
            "pack_id": self.pack_id,
            "state": self.state,
        }

    async def set_pack(self, pack):
        self.pack_id = pack.id
        self.game.set_pack(deepcopy(pack))

    async def add_player(self, uuid: str):
        self.players.append(uuid)
        await self.game.add_player(uuid)
        await self.broadcaster.add_socket(uuid, None)

    async def remove_player(self, uuid: str):
        self.players.remove(uuid)
        self.broadcaster.sockets.pop(uuid)
        await self.game.remove_player(uuid)

    @property
    def state(self):
        return 0 if not self.game else self.game.state

    async def play_game(self):
        try:
            await self.game.play()
        except:
            self.game.state = GameState.STATE_NOT_STARTED
            logging.exception(traceback.format_exc())

    async def play(self):
        c = self.game.can_play()
        if c:
            self.game_task = asyncio.create_task(self.play_game())
        return c

    async def pause(self):
        if self.state != GameState.STATE_NOT_STARTED:
            await self.game.pause()
            return True
        return False
