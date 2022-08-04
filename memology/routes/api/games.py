import typing
from fastapi import HTTPException, Path
from fastapi import APIRouter, Depends

from memology.types.game import Game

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
async def create_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    if auth_data["auth"] == 0:
        raise HTTPException(403, get_error(6))
    if name in state.games:
        raise HTTPException(409, get_error(11))
    state.games[name] = Game()
    return {"response": 1, "lobby_name": name}


@router.post("/{name}/join")
async def join_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby not in [None, name]:
        raise HTTPException(403, get_error(12))
    if state.online[uuid].lobby == name:
        raise HTTPException(403, get_error(13))
    if name not in state.games:
        raise HTTPException(409, get_error(10))
    await state.games[name].add_player(uuid)
    state.online[uuid].lobby = name
    return {"response": 1, "lobby_name": name}

@router.post("/{name}/start")
async def start_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby != name:
        raise HTTPException(403, get_error(12))
    c = state.games[name].play()
    return {"response": int(c)}
