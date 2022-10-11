from pydantic import BaseModel, Field, constr

cleanstr = constr(strip_whitespace=True)


class ChangePasswordModel(BaseModel):
    old_password: str
    new_password: str


class ChangeNicknameModel(BaseModel):
    nickname: cleanstr = Field(min_length=4, max_length=32)


class Sort(BaseModel):
    order: str = Field("name")
    direction: int = Field(0, ge=0, le=1)


class SearchModel(BaseModel):
    query: str | None = Field(max_length=24)
    sort: Sort
    offset: int = 0
    count: int = Field(10, gt=0, le=100)


class PackModel(BaseModel):
    name: str = Field(min_length=4, max_length=64)
    tags: list | None
    desc: str | None = Field(max_length=1024)


class LobbyModel(BaseModel):
    pack_id: int = Field(1, gt=0)
    max_players: int = Field(6, gt=0, le=20)
    password: str | None = Field(max_length=16)


class LobbyJoinModel(BaseModel):
    password: str | None = Field(max_length=16)


class LoginModel(BaseModel):
    username: cleanstr = Field(regex=r"[a-zA-Z\-_]+", min_length=4, max_length=16)
    password: str | None


class RegisterModel(BaseModel):
    username: cleanstr = Field(regex=r"[a-zA-Z\-_]+", min_length=4, max_length=16)
    nickname: cleanstr = Field(min_length=4, max_length=32)
    password: str | None
