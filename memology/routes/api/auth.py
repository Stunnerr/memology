from datetime import datetime
from uuid import uuid4
from fastapi.responses import JSONResponse
from fastapi import Form, HTTPException
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from jose import jwt
from passlib.hash import bcrypt

from memology.utils import clear_field, get_error
from ...dependencies.access import check_no_token
from ...main import state

router = APIRouter(
    prefix="/auth", tags=["auth"], dependencies=[Depends(check_no_token)]
)


class LoginModel(BaseModel):
    username: str
    password: str | None


async def create_token(uuid, username):
    state.online[uuid] = username
    ts = datetime.now().timestamp()
    token = jwt.encode(
        {"uuid": uuid, "exp_ts": ts + 1209600, "auth": 1},
        state.SECRET_KEY,
        algorithm=state.ALGORITHM,
    )
    resp = JSONResponse({"token": token})
    resp.set_cookie(key="token", value=token)
    return resp


@router.post("/login")
async def login(login_data: LoginModel):
    uuid = uuid4().hex
    username, password = clear_field(login_data.username.lower()), login_data.password
    if password is None:
        return await create_token(uuid, username)
    cursor = await state.db.execute(
        "SELECT * FROM users WHERE username=?", (username,)
    )
    account = await cursor.fetchone()
    if account is None or not bcrypt.verify(password, account[2]):
        raise HTTPException(401, get_error(2))
    uuid = account[0]
    return await create_token(uuid, username)


@router.post("/register")
async def register(login_data: LoginModel):
    username, password = clear_field(login_data.username.lower()), login_data.password
    cursor = await state.db.execute(
        "SELECT * FROM users WHERE username=?", (username,)
    )
    accounts = await cursor.fetchall()
    print(accounts)
    if len(accounts) > 0:
        raise HTTPException(409, get_error(8))
    uuid = uuid4().hex
    cursor = await cursor.execute(
        "INSERT INTO users VALUES(?, ?, ?, 'user', 0)",
        (uuid, username, bcrypt.hash(password)),
    )
    await cursor.close()
    await state.db.commit()
    return await create_token(uuid, username)
