from fastapi import Cookie, HTTPException

from datetime import datetime
from jose import jwt

from memology.utils import get_error
from .. import main

state = main.state
print(id(state), id(main.state))

async def check_token(token: str | None = Cookie(default=None)):
    if token is None:
        raise HTTPException(401, get_error(3))
    try:
        decoded = jwt.decode(token, state.SECRET_KEY, state.ALGORITHM)
    except:
        raise HTTPException(401, get_error(4))
    if not isinstance(decoded, dict):
        raise HTTPException(401, get_error(4))
    if not {"uuid", "exp_ts", "auth"}.issubset(set(decoded)):
        raise HTTPException(401, get_error(4))
    if datetime.now().timestamp() > decoded["exp_ts"]:
        raise HTTPException(401, get_error(5))
    uuid = decoded["uuid"]
    auth = decoded["auth"]
    if uuid not in state.online:
        raise HTTPException(401, get_error(4))
    return {"uuid": uuid, "auth": auth}

async def check_no_token(token: str | None = Cookie(default=None)):
    try:
        check_token(token)
        raise HTTPException(401, get_error(7))
    except:
        pass