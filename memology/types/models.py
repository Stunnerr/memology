from enum import Enum
from pydantic import BaseModel, Field, constr

username_str = constr(
    strip_whitespace=True, regex=r"[a-zA-Z\-_]+", min_length=4, max_length=24
)
nickname_str = constr(strip_whitespace=True, min_length=4, max_length=32)


class ChangePasswordModel(BaseModel):
    old_password: str
    new_password: str


class ChangeNicknameModel(BaseModel):
    nickname: nickname_str


class SortField(Enum):
    name = "name"
    desc = "desc"
    games = "games"


class SortOrder(Enum):
    ASC = 1
    DESC = 0


class Sort(BaseModel):
    field: SortField = Field(SortField.games)
    order: SortOrder = Field(SortOrder.DESC)


class SearchModel(BaseModel):
    query: str = Field("", max_length=24)
    author: str = Field("")
    sort: Sort
    offset: int = 0
    count: int = Field(10, gt=0, le=100)


class PackModel(BaseModel):
    name: str = Field(min_length=4, max_length=64)
    tags: list[str] | None
    desc: str | None = Field(max_length=1024)


class LobbyModel(BaseModel):
    pack_id: int = Field(1, gt=0)
    max_players: int = Field(6, gt=2, le=20)
    password: str = Field("", max_length=16)


class LobbyJoinModel(BaseModel):
    password: str = Field("", max_length=16)


class LoginModel(BaseModel):
    username: username_str
    password: str | None


class RegisterModel(BaseModel):
    username: username_str
    nickname: nickname_str
    password: str | None
