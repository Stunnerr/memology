from fastapi import Cookie, HTTPException, Query

from datetime import datetime
from jose import jwt

from memology.utils import get_error
from memology.main import state


async def check_token(token: str | None = Query(default=None), session: str | None = Cookie(default=None)):
    session = token or session
    if session is None:
        raise HTTPException(401, get_error(3))
    try:
        decoded = jwt.decode(session, state.SECRET_KEY, state.ALGORITHM)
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

async def check_no_token(token: str | None = Query(default=None), session: str | None = Cookie(default=None)):
    try:
        await check_token(token, session)
        raise HTTPException(401, get_error(7))
    except:
        pass