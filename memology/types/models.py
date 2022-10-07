from pydantic import BaseModel, Field


class ChangePasswordModel(BaseModel):
    old_password: str
    new_password: str


class PackModel(BaseModel):
    name: str = Field(max_length=64)
    tags: list | None
    desc: str | None = Field(max_length=1024)


class LobbyModel(BaseModel):
    pack_id: int = 1
    max_players: int = 6
    password: str | None = Field(max_length=16)


class LoginModel(BaseModel):
    username: str = Field(regex=r"[a-zA-Z\-_]+", max_length=16)
    password: str | None


class RegisterModel(BaseModel):
    username: str = Field(regex=r"[a-zA-Z\-_]+", max_length=16)
    nickname: str
    password: str | None
