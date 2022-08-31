import asyncio
import logging
import traceback
from typing import List
from memology.types.broadcaster import WebSocketBroadcaster

from memology.types.modes._base import BaseGameMode
from memology.types.modes.classic import GameMode
from memology.utils import create_pack


class Game:
    players: List[str]
    broadcaster = WebSocketBroadcaster()
    game: BaseGameMode
    game_task: asyncio.Task
    packname: str

    def __init__(self) -> None:
        self.players = []
        self.packname = "1"
        self.game = GameMode(self.players, self.broadcaster, create_pack(self.packname))

    def to_dict(self):
        return {"players": self.players, "mode": self.game.mode_name, "state": self.state}

    async def add_player(self, uuid: str):
        self.players.append(uuid)
        await self.broadcaster.add_socket(uuid, None)
        self.game.add_player(uuid)

    async def remove_player(self, uuid: str):
        self.players.remove(uuid)
        self.broadcaster.sockets.pop(uuid)
        self.game.remove_player(uuid)


    @property
    def state(self):
        return 0 if not self.game else self.game.state

    async def play_game(self):
        try:
            await self.game.play()
        except:
            logging.exception(traceback.format_exc())

    def play(self):
        c = self.game.can_play()
        if c:
            self.game_task = asyncio.create_task(self.play_game())
        return c