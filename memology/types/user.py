class User:
    auth: bool
    username: str
    _nickname: str | None = None
    lobby: str | None = None

    def __init__(self, username, auth) -> None:
        self.username = username
        self.auth = auth

    @property
    def nickname(self):
        return self._nickname or self.username
    
    @nickname.setter
    def set_nickname(self, nickname):
        self._nickname = nickname
    