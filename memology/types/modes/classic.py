import asyncio
import logging
from time import time
from typing import List
from memology.types.broadcaster import WebSocketBroadcaster
from memology.types.modes._base import BaseGameMode
from memology.types.pack import Card
from memology.types.states import GameState
from memology.types.user import Player


class GameMode(BaseGameMode):
    mode_name = "classic"
    event_id = 0
    table: List[Card] = []
    judge: Player = None
    event: asyncio.Event
    pause_time: int

    def __init__(self, players: List[str], broadcaster: WebSocketBroadcaster) -> None:
        super().__init__(players, broadcaster)
        self.timer_start = 0
        self.timer_time = 0
        self.current_meme = None
        self.pause_time = 0
        self.event = asyncio.Event()
        self.event.set()

    async def add_player(self, uuid):
        player = Player(uuid)
        if not self.judge:
            player.role = "judge"
            self.judge = player
        else:
            player.role = "player"
            self.players.append(player)
        if self.judge and self.players and self.state == GameState.STATE_WAITING_FOR_PLAYERS:
            await self.wait_for_players()
        await self.broadcaster.broadcast(
            {
                "event": {
                    "type": 8,  # player joined
                    "id": self.event_id,
                    "uuid": uuid,
                    "role": player.role,
                }
            }
        )

    async def remove_player(self, uuid):
        if self.judge.uuid == uuid:
            self.judge = None
            await self.wait_for_players()
        else:
            player = [x for x in self.players if x.uuid == uuid][0]
            self.game_pack.cards1.extend(player.hand)
            self.players.remove(player)
            if not self.players and not self.event.is_set():
                await self.wait_for_players()
        await self.broadcaster.broadcast(
            {
                "event": {
                    "type": 9,  # player left
                    "id": self.event_id,
                    "uuid": uuid,
                }
            }
        )

    def can_play(self):
        return bool(self.players) and bool(self.judge)

    async def wait_for_players(self):
        if self.state == GameState.STATE_WAITING_FOR_PLAYERS:
            self.timer_start += time() - self.pause_time
            self.pause_time = 0
            await self.update_state(self.prev_state, self.timer_start, self.timer_time)
            self.event.clear()
        elif self.event.is_set():
            self.prev_state = GameState.STATE_WAITING_FOR_PLAYERS
        else:
            self.prev_state = self.state
            await self.update_state(
                GameState.STATE_WAITING_FOR_PLAYERS, self.timer_start, self.timer_time
            )
            self.pause_time = time()
            self.event.set()

    async def pause(self):
        if self.event.is_set():
            self.timer_start += time() - self.pause_time
            self.pause_time = 0
            await self.update_state(self.prev_state, self.timer_start, self.timer_time)
            if self.prev_state != GameState.STATE_WAITING_FOR_PLAYERS:
                self.event.clear()
        else:
            self.prev_state = self.state
            await self.update_state(
                GameState.STATE_PAUSED, self.timer_start, self.timer_time
            )
            self.pause_time = time()
            self.event.set()

    async def ask_hand(self, player: Player, event_id: int):
        answer = await self.broadcaster.ask(player.uuid, event_id)
        c = dict((x.id, x) for x in player.hand)
        return c.get(answer)

    async def ask_judge(self, event_id: int):
        answer = await self.broadcaster.ask(self.judge.uuid, event_id)
        c = dict((x.id, x) for x in self.table)
        return c.get(answer)

    def get_data(self, uuid: str):
        player = ([x for x in self.players if x.uuid == uuid] or [self.judge])[0]
        d = dict(
            state=self.state.value,
            timer={"start": int(self.timer_start * 1000), "time": self.timer_time},
            table=[x.dict() for x in self.table],
            role=player.role,
            meme=self.current_meme.dict() if self.current_meme else None,
            hand=[x.dict() for x in player.hand],
        )
        return d

    async def update_state(self, state, t_start=0, t_time=0):
        self.event_id += 1
        self.state = state
        self.timer_start = t_start
        self.timer_time = t_time
        await self.broadcaster.broadcast(
            {
                "event": {
                    "type": 1,
                    "id": self.event_id,
                    "state": state.value,
                    "timer": {"start": int(t_start * 1000), "time": t_time},
                }
            }
        )

    async def play(self):
        # Start the game
        await self.update_state(GameState.STATE_STARTED)
        if len(self.players) * 3 - len(self.game_pack.cards2) > 2:
            raise ValueError("Too many players")
        # give everybody cards
        await self.event.wait()
        for player in self.players:
            for _ in range(min(len(self.game_pack.cards2), 3)):
                card = self.game_pack.cards2.pop()
                card.owner_id = player.uuid
                player.hand.append(card)
            await self.broadcaster.send_personal(
                player.uuid,
                {"event": {"type": 2, "hand": [x.dict() for x in player.hand]}},
            )
        # Actually start the game
        await self.event.wait()
        await self.update_state(GameState.STATE_STARTED, time(), 4)
        while self.timer_start + self.timer_time > time():
            await self.event.wait()
            await asyncio.sleep(0.2)
        # Play while there are cards left
        while (
            len(self.game_pack.cards1) > 0
            and len([card for x in self.players for card in x.hand]) > 0
        ):
            await self.event.wait()
            # Change some vars
            self.won_card = None
            self.event_id += 1
            self.current_meme = self.game_pack.cards1.pop()
            await self.broadcaster.broadcast(
                {
                    "event": {
                        "type": 3,
                        "id": self.event_id,
                        "memes": [self.current_meme.dict()],
                    }
                }
            )
            # print("Current meme:", self.current_meme)
            # Fun part 1
            await self.update_state(GameState.STATE_PLAYERS_CHOOSING, time(), 45)
            # 45 seconds of card picking part
            while (
                len(self.table) < len(self.players)
                and self.timer_start + self.timer_time > time()
            ):
                await self.event.wait()
                for player in self.players:
                    # bruh method
                    ans = await self.ask_hand(player, self.event_id)
                    if ans is not None:
                        self.table.append(ans)
                        player.hand.remove(ans)
                        # tell everyone there's new card
                        await self.broadcaster.broadcast(
                            {
                                "event": {
                                    "type": 5,
                                    "id": self.event_id,
                                    "cnt": len(self.table),
                                }
                            }
                        )
                # cpu anti-explosion
                await asyncio.sleep(0.1)
            # workaround
            self.event_id += 1
            # print("Table:", self.table)
            # Fun part 2
            await self.update_state(GameState.STATE_JUDGE_CHOOSING, time(), 30)
            await self.event.wait()
            self.event_id += 1
            await self.broadcaster.broadcast(
                {
                    "event": {
                        "type": 6,
                        "id": self.event_id,
                        "cards": [x.dict() for x in self.table],
                    }
                }
            )
            while self.timer_time + self.timer_start > time():
                await self.event.wait()
                ans = await self.ask_judge(self.event_id)
                if ans is not None:
                    self.won_card = ans
                    await self.broadcaster.broadcast(
                        {
                            "event": {
                                "type": 7,
                                "id": self.event_id,
                                "meme": self.current_meme.dict(),
                                "card": ans.dict(),
                                "player": ans.owner_id,
                            }
                        }
                    )
                    break
                await asyncio.sleep(0.5)
            await self.event.wait()
            await self.update_state(GameState.STATE_ROUND_END, time(), 5)
            logging.info("Funniest meme: %s + %s", self.current_meme, self.won_card)
            await asyncio.sleep(5)
            for player in self.players:
                await self.event.wait()
                if len(player.hand) < 3:
                    cnt = max(len(player.hand) - 3, -len(self.game_pack.cards2))
                    player.hand.extend(self.game_pack.cards2[cnt:])
                    del self.game_pack.cards2[cnt:]
                    await self.event.wait()
                    await self.broadcaster.send_personal(
                        player.uuid,
                        {"event": {"type": 2, "hand": [x.dict() for x in player.hand]}},
                    )
            await self.event.wait()
            self.table.clear()
            await self.broadcaster.broadcast(
                {
                    "event": {
                        "type": 5,
                        "id": self.event_id,
                        "cnt": 0,
                    }
                }
            )
        logging.info("Game %s ended.")
        await self.update_state(GameState.STATE_FINISHED)
