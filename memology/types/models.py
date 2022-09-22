from pydantic import BaseModel, Field

class PackModel(BaseModel):
    name: str = Field(max_length=64)

class LoginModel(BaseModel):
    username: str = Field(regex=r"[a-zA-Z\-_]+", max_length=16)
    password: str | None

class RegisterModel(BaseModel):
    username: str = Field(regex=r"[a-zA-Z\-_]+", max_length=16)
    nickname: str
    password: str | None

