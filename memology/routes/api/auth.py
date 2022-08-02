from datetime import datetime
import logging
from uuid import uuid4
from fastapi.responses import JSONResponse
from fastapi import Form, HTTPException
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from jose import jwt
from passlib.hash import bcrypt
from memology.types.user import User
from ...utils import get_error

from ...dependencies.access import check_no_token
from ...main import state

router = APIRouter(
    prefix="/auth", tags=["auth"], dependencies=[Depends(check_no_token)]
)


class LoginModel(BaseModel):
    username: str = Field(regex=r"[\w\-]+")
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


@router.post("/login")
async def login(login_data: LoginModel):
    uuid = uuid4().hex
    username, password = login_data.username.lower(), login_data.password
    if password is None:
        return await create_token(uuid, username, False)
    cursor = await state.db.execute("SELECT * FROM users WHERE username=?", (username,))
    account = await cursor.fetchone()
    if account is None or not bcrypt.verify(password, account[2]):
        raise HTTPException(401, get_error(2))
    uuid = account[0]
    return await create_token(uuid, username, True)


@router.post("/register")
async def register(login_data: LoginModel):
    username, password = login_data.username.lower(), login_data.password
    cursor = await state.db.execute("SELECT * FROM users WHERE username=?", (username,))
    accounts = await cursor.fetchall()
    logging.debug(str(accounts))
    if len(accounts) > 0:
        raise HTTPException(409, get_error(8))
    uuid = uuid4().hex
    cursor = await cursor.execute(
        "INSERT INTO users VALUES(?, ?, ?, 'user', 0)",
        (uuid, username, bcrypt.hash(password)),
    )
    await cursor.close()
    await state.db.commit()
    return await create_token(uuid, username, True)
