import asyncio
from datetime import datetime
from threading import Event

from pathlib import Path
from .game_types import *
from . import utils
import random
import typing
import time


class GameState:
    NOT_STARTED = 0
    STARTED = 1
    PLAYERS_CHOOSING = 2
    JUDGE_CHOOSING = 3
    ROUND_END = 4
    PAUSED = 5
    FINISHED = 6


class User:
    uuid: str = ""
    nickname: str = ""
    sex: str = ""
    lobby_name: str = None

    def __init__(self, nickname, sex) -> None:
        self.nickname = nickname
        self.sex = sex


class Player:
    uuid: str = ""
    hand: typing.List[Card] = []
    table: typing.List[Card] = []
    prizes: typing.List[Card] = []
    current_event: typing.Tuple[int, float] = None
    chosen_card: Card = None
    answer_sent: bool = False

    def __init__(self, uuid, hand=[]) -> None:
        self.uuid = uuid
        self.hand = hand

    def ask_hand(self, event_id):
        if self.current_event[1] < event_id:
            self.current_event = (0, event_id)
            return 0
        if self.chosen_card is not None:
            self.answer_sent = True
            return 1
        return self.answer_sent * 2

    def ask_table(self, table, event_id):
        self.table = table
        if self.current_event[1] < event_id:
            self.current_event = (1, event_id)
            return 0
        if self.chosen_card is not None:
            self.answer_sent = True
            return 1
        return self.answer_sent * 2

    def get_question(self):
        if self.current_event == None or self.answer_sent == 1:
            return None
        if self.current_event[0]:
            return 0, self.hand
        else:
            return 1, self.table

    def choose_from_hand(self):
        c = random.choice(self.hand)
        del self.hand[self.hand.index(c)]
        return c

    def choose_from_table(self, table: typing.List[str]):
        return random.choice(table)


class GamePack:
    pack_id: str
    text_cards: typing.List[TextCard] = []
    img_cards: typing.List[ImageCard] = []

    def __init__(self, id: str = "1") -> None:
        self.pack_id = id
        p = Path(f"instance_data/packs/{id}/")
        txt = p / 'texts.txt'
        p1 = p / 'cards'
        for file in p1.iterdir():
            self.img_cards.append(ImageCard(str(file)))
        for s in txt.read_text().splitlines():
            self.text_cards.append(TextCard(s))


    def shuffle(self):
        random.shuffle(self.text_cards)
        random.shuffle(self.img_cards)

class Game:
    pack: GamePack = GamePack()
    text_cards = []
    img_cards = []
    players: typing.Dict[str, Player] = {}
    judge: str = None
    state: int = GameState.NOT_STARTED
    table: typing.List[Card] = []
    current_meme: Card = None
    won_card: Card = None
    event_number = 0
    timer_start = 0
    timer_time = 0

    def __init__(self, pack=None, players={}):
        self.pack = pack
        self.players = players

    async def play(self):
        self.state = GameState.STARTED
        self.event_number += 1
        self.pack.shuffle()
        self.text_cards = self.pack.text_cards.copy()
        self.img_cards = self.pack.img_cards.copy()
        card_count = min(3, len(self.text_cards) // len(self.players))
        if card_count == 0:
            raise IndexError("Too many players, cannot give cards")
        for player in self.players:
            for _ in range(card_count):
                player.hand.append(self.text_cards.pop())
                player.hand[-1].owner_id = player.uuid
        self.timer_start = datetime.now().timestamp()
        self.timer_time = 4
        self.event_number += 1
        await utils.wait_until(self.timer_start + 4)
        while (
            len(self.img_cards) > 0
            or len([card for x in self.players for card in x.hand]) > 0
        ):
            self.won_card = None
            self.state = GameState.PLAYERS_CHOOSING
            self.current_meme = self.img_cards.pop()
            # print("Current meme:", self.current_meme)
            self.timer_start = datetime.now().timestamp()
            self.timer_time = 45
            self.event_number += 1
            while (
                len(self.table) < len(self.players)
                or self.timer_start + self.timer_time - datetime.now().timestamp() > 0.6
            ):
                for player in self.players:
                    ans = player.ask_hand(event_id=self.timer_start)
                    if ans == 1:
                        self.table.append(player.chosen_card)
                        player.chosen_card = None
                        self.event_number += 1
                        answers += 1
                await asyncio.sleep(0.5)
            if self.timer_start + self.timer_time - datetime.now().timestamp() > 0.1:
                await asyncio.sleep(0.03)
            # print("Table:", self.table)
            self.state = GameState.JUDGE_CHOOSING
            self.timer_start = datetime.now().timestamp()
            self.timer_time = 30
            self.event_number += 1
            while datetime.now().timestamp() + self.timer_time - self.timer_start > 0.3:
                ans = self.players[self.judge].ask_table(
                    self.table, event_id=self.timer_start
                )
                if ans == 1:
                    self.won_card = self.players[self.judge].chosen_card
                    break
                timer += 1
                await asyncio.sleep(0.5)
            self.state = GameState.ROUND_END
            self.event_number += 1
            # print("Funniest meme:", self.current_meme, "+", self.won_card)
            for player in self.players:
                if player.uuid == self.won_card.owner_id:
                    player.prizes.append(self.current_meme)
                if len(player.hand) < 3:
                    cnt = max(len(player.hand) - 3, -len(self.text_cards))
                    player.hand.extend(self.text_cards[cnt:])
                    del self.text_cards[cnt:]
            self.table.clear()
        print("Game ended.")


class Lobby:
    game: Game = None
    admin: str
    players: typing.Dict[str, Player] = []

    def __init__(self, name: str, uuid: str) -> None:
        self.name = name
        self.admin = uuid
        self.players.append(uuid)
        self.game = Game(players={uuid: Player(uuid)})

    def add_user(self, uuid: str, role: str):
        self.players.append(uuid)
        self.game.players["uuid"] = Player(uuid)
        if role == "judge":
            if self.game.judge:
                raise ValueError("Judge already exists.")
            self.game.judge = uuid

    def change_admin(self, uuid: str):
        self.admin = uuid

    def rename_lobby(self, new_name: str):
        self.name = new_name

    def start_game(self):
        if self.game.judge and self.game.players > 1:
            asyncio.get_event_loop().create_task(self.game.play())

    def remove_user(self, uuid: str):
        self.players.pop(uuid)
        if self.game.judge == uuid:
            self.game.judge = None
        self.game.players.pop(uuid)
        return True


class Memology:
    lobbies: typing.Dict[str, Lobby] = {}
    users: typing.Dict[str, User] = {}

    def __init__(self) -> None:
        pass

    def get_lobby(self, lobby_name):
        if lobby_name not in self.lobbies.keys():
            raise ValueError(f"Lobby with name {lobby_name} does not exist.")
        return self.lobbies[lobby_name]

    def get_lobby_list(self):
        return self.lobbies.keys()

    def create_lobby(self, lobby_name: str, creator: str):
        if lobby_name in self.lobbies.keys():
            raise ValueError(f"Lobby with name {lobby_name} already exists.")
        self.lobbies[lobby_name] = Lobby(name=lobby_name, uuid=creator)
        self.join_lobby(lobby_name, creator, "player")

    def rename_lobby(self, old_name: str, new_name: str):
        if old_name in self.lobbies.keys():
            raise ValueError(f"Lobby with name {old_name} does not exist.")
        if new_name in self.lobbies.keys():
            raise ValueError(f"Lobby with name {new_name} already exists.")
        self.lobbies[new_name] = self.lobbies[old_name]
        self.lobbies.pop(old_name)

    def join_lobby(self, lobby_name: str, uuid: str, role: str):
        if self.users[uuid].lobby_name not in ['', lobby_name]:
            raise ValueError("You are in other lobby.")
        if lobby_name not in self.lobbies:
            raise ValueError(f"Lobby with name {lobby_name} does not exist.")
        self.users[uuid].lobby_name = lobby_name
        self.lobbies[lobby_name].add_user(uuid, role)
