from datetime import datetime
import logging
from uuid import uuid4
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from jose import jwt
from passlib.hash import bcrypt
from memology.types.exceptions import APIException
from memology.types.user import User

from memology.dependencies.access import check_token, check_no_token
from memology.main import state

router = APIRouter(
    prefix="/auth", tags=["auth"]
)


class LoginModel(BaseModel):
    username: str = Field(regex=r"[\w\-_]+", max_length=16)
    password: str | None

class RegisterModel(BaseModel):
    username: str = Field(regex=r"[\w\-_]+", max_length=16)
    nickname: str
    password: str | None


async def create_token(uuid, username, auth):
    state.online[uuid] = User(username, auth)
    ts = datetime.now().timestamp()
    token = jwt.encode(
        {"uuid": uuid, "exp_ts": ts + 1209600, "auth": int(auth)},
        state.SECRET_KEY,
        algorithm=state.ALGORITHM,
    )
    resp = JSONResponse({"token": token})
    resp.set_cookie(key="session", value=token)
    return resp


@router.post("/login", dependencies=[Depends(check_no_token)])
async def login(login_data: LoginModel):
    uuid = uuid4().hex
    username, password = login_data.username.lower(), login_data.password
    if not password:
        return await create_token(uuid, username, False)
    cursor = await state.db.execute("SELECT * FROM users WHERE username=?", (username,))
    account = await cursor.fetchone()
    if account is None or not bcrypt.verify(password, account[2]):
        raise APIException(1)
    uuid = account[0]
    return await create_token(uuid, username, True)


@router.post("/register", dependencies=[Depends(check_no_token)])
async def register(register_data: RegisterModel):
    username, nickname, password = register_data.username.lower(), register_data.nickname, register_data.password
    cursor = await state.db.execute("SELECT * FROM users WHERE username=?", (username,))
    accounts = await cursor.fetchall()
    logging.debug(str(accounts))
    if len(accounts) > 0:
        raise APIException(7)
    uuid = uuid4().hex
    cursor = await cursor.execute(
        "INSERT INTO users VALUES(?, ?, ?, ?, 'user', 0)",
        (uuid, username, nickname, bcrypt.hash(password)),
    )
    await cursor.close()
    await state.db.commit()
    return await create_token(uuid, username, True)

@router.delete("/logout")
async def logout(auth_data = Depends(check_token)):
    uuid = auth_data['uuid']
    user = state.online[uuid]
    if user.lobby:
        state.games[user.lobby].remove_player(uuid)
    state.online.pop(user)
    return {"response": 1}