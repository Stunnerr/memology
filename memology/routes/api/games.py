import typing
from fastapi import HTTPException, Path
from fastapi import APIRouter, Depends

from ...utils import get_error
from ...dependencies.access import check_token
from ...main import state

router = APIRouter(
    prefix="/games",
    tags=["games"],
    dependencies=[Depends(check_token)],
)


@router.get("/")
def get_games():
    return state.games.keys()


@router.get("/{name}")
def get_game(name: str = Path(default=..., regex=r"[\w\-.]+")):
    if name not in state.games:
        raise HTTPException(404, get_error(10))
    return state.games[name]


@router.post("/{name}")
def create_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    if auth_data["auth"] == 0:
        raise HTTPException(403, get_error(6))
    if name in state.games:
        raise HTTPException(409, get_error(11))
    state.games[name] = name
    return {"response": 1, "lobby_name": name}


@router.post("/{name}/join")
def join_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby is not None:
        raise HTTPException(403, get_error(12))
    if name not in state.games:
        raise HTTPException(409, get_error(10))
    state.games[name].players.append(uuid)
    state.online[uuid].lobby = name
    return {"response": 1, "lobby_name": name}
