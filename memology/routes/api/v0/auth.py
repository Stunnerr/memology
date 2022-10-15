from time import time
from uuid import uuid4
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends
from jose import jwt
from passlib.hash import bcrypt
from memology.types.exceptions import APIException
from memology.types.models import LoginModel, RegisterModel
from memology.types.user import User

from memology.dependencies.access import check_token, check_no_token
from memology.main import state

router = APIRouter(prefix="/auth", tags=["auth"])


async def create_token(uuid, username, nickname, auth):
    state.online[uuid] = User(uuid, username, nickname, auth)
    ts = time()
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
        return await create_token(uuid, username, username, False)
    cursor = await state.db.execute(
        "SELECT uuid, nickname, pwdhash FROM users WHERE username=?", (username,)
    )
    account = await cursor.fetchone()
    if account is None or not bcrypt.verify(password, account[2]):
        raise APIException(1)
    uuid, nickname = account[:2]
    return await create_token(uuid, username, nickname, True)


@router.post("/register", dependencies=[Depends(check_no_token)])
async def register(register_data: RegisterModel):
    username, nickname, password = (
        register_data.username.lower(),
        register_data.nickname,
        register_data.password,
    )
    accounts = await state.db.execute_fetchall(
        "SELECT uuid FROM users WHERE username=?", (username,)
    )
    if len(accounts) > 0:
        raise APIException(7)
    uuid = uuid4().hex
    cursor = await state.db.execute(
        "INSERT INTO users VALUES(?, ?, ?, ?, 'user')",
        (uuid, username, nickname, bcrypt.hash(password)),
    )
    await cursor.close()
    await state.db.commit()
    return await create_token(uuid, username, nickname, True)


@router.delete("/logout")
async def logout(auth_data=Depends(check_token)):
    uuid = auth_data["uuid"]
    user = state.online[uuid]
    if user.lobby:
        await state.games[user.lobby].remove_player(uuid)
    state.online.pop(uuid)
    return {"response": 1}
