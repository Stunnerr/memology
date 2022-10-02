from fastapi import Cookie, Query

from datetime import datetime
from jose import jwt
from memology.types.exceptions import APIException

from memology.main import state


async def check_auth(
    token: str | None = Query(default=None), session: str | None = Cookie(default=None)
):
    auth_data = check_token(token, session)
    if auth_data["auth"] == 0:
        raise APIException(5)
    return auth_data


async def check_token(
    token: str | None = Query(default=None), session: str | None = Cookie(default=None)
):
    session = token or session
    if session is None:
        raise APIException(3)
    try:
        decoded = jwt.decode(session, state.SECRET_KEY, state.ALGORITHM)
    except:
        raise APIException(4)
    if not isinstance(decoded, dict):
        raise APIException(4)
    if not {"uuid", "exp_ts", "auth"}.issubset(set(decoded)):
        raise APIException(4)
    if datetime.now().timestamp() > decoded["exp_ts"]:
        raise APIException(5)
    uuid = decoded["uuid"]
    auth = decoded["auth"]
    if uuid not in state.online:
        raise APIException(4)
    return {"uuid": uuid, "auth": auth}


async def check_no_token(
    token: str | None = Query(default=None), session: str | None = Cookie(default=None)
):
    try:
        await check_token(token, session)
        raise APIException(7)
    except:
        pass
