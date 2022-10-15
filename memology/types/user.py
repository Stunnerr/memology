from typing import List

from memology.types.pack import Card


class User:
    auth: bool
    username: str
    uuid: str
    _nickname: str | None = None
    lobby: str | None = None

    def __init__(self, uuid, username, nickname, auth) -> None:
        self.uuid = uuid
        self.username = username
        self._nickname = nickname
        self.auth = auth

    @property
    def nickname(self):
        return self._nickname or self.username

    @nickname.setter
    def nickname(self, nickname):
        self._nickname = nickname


class Player:
    hand: List[Card]
    uuid: str

    def __init__(self, uuid) -> None:
        self.uuid = uuid
        self.hand = []
