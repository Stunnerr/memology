import typing
from fastapi import Path
from fastapi import APIRouter, Depends
from memology.types.exceptions import APIException

from memology.types.game import Game

from memology.dependencies.access import check_token
from memology.main import state

router = APIRouter(
    prefix="/games",
    tags=["games"],
    dependencies=[Depends(check_token)],
)


@router.get("/")
def get_games():
    return {"response": 1, "games": list(state.games.keys())}


@router.get("/{name}")
def get_game(name: str = Path(default=..., regex=r"[\w\-.]+")):
    if name not in state.games:
        raise APIException(10)
    game_json = state.games[name].to_dict()
    game_json['name'] = name
    game_json['players'] = [dict(uuid=uuid, name=state.online[uuid].nickname) for uuid in game_json['players']]
    return {"response": 1, "game": game_json}


@router.post("/{name}")
async def create_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    if auth_data["auth"] == 0:
        raise APIException(5)
    if name in state.games:
        raise APIException(11)
    state.games[name] = Game()
    return {"response": 1, "lobby_name": name}


@router.post("/{name}/join")
async def join_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby not in [None, name]:
        raise APIException(12)
    if state.online[uuid].lobby == name:
        raise APIException(13)
    if name not in state.games:
        raise APIException(10)
    await state.games[name].add_player(uuid)
    state.online[uuid].lobby = name
    return {"response": 1, "lobby_name": name}

@router.delete("/{name}/leave")
async def leave_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby is None:
        raise APIException(14)
    if state.online[uuid].lobby != name:
        raise APIException(12)
    await state.games[name].remove_player(uuid)
    state.online[uuid].lobby = name
    return {"response": 1, "lobby_name": name}


@router.post("/{name}/start")
async def start_game(
    name: str = Path(default=..., regex=r"[\w\-.]+"),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby != name:
        raise APIException(12)
    c = state.games[name].play()
    return {"response": int(c)}
