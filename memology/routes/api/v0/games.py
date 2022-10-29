import typing
from fastapi import Path
from fastapi import APIRouter, Depends
from memology.types.exceptions import APIException

from memology.types.game import Game

from memology.dependencies.access import check_token, check_auth
from memology.main import state
from memology.types.models import LobbyJoinModel, LobbyModel
from memology.types.states import GameState
from memology.utils import load_pack

name_regex = r"[\w\-. ]+"

router = APIRouter(
    prefix="/games",
    tags=["games"],
    dependencies=[Depends(check_token)],
)


@router.get("/")
def get_games():
    return {"response": 1, "games": list(state.games.keys())}


@router.get("/{name}")
def get_game(name: str = Path(default=..., regex=name_regex)):
    if name not in state.games:
        raise APIException(10)
    game_json = state.games[name].to_dict()
    game_json["name"] = name
    game_json["players"] = [
        dict(uuid=uuid, name=state.online[uuid].nickname)
        for uuid in game_json["players"]
    ]
    return {"response": 1, "game": game_json}


@router.post("/{name}", dependencies=[Depends(check_auth)])
async def create_game(model: LobbyModel, name: str = Path(default=..., regex=name_regex)):
    if name in state.games:
        raise APIException(11)
    pack_id, max_players, password = model.dict().values()
    try:
        pack = await load_pack(pack_id, state)
    except:
        raise APIException(19)
    lobby = state.games[name] = Game(max_players, password)
    await lobby.set_pack(pack)
    return {"response": 1, "lobby_name": name}


@router.put("/{name}", dependencies=[Depends(check_auth)])
async def update_game(model: LobbyModel, name: str = Path(default=..., regex=name_regex)):
    if name not in state.games:
        raise APIException(10)
    lobby = state.games[name]
    if lobby.state != GameState.STATE_NOT_STARTED:
        raise APIException(18)
    pack_id, max_players, password = model.dict().values()
    try:
        pack = await load_pack(pack_id, state)
    except:
        raise APIException(19)
    await lobby.set_pack(pack)
    lobby.max_players = max_players
    lobby.password = password
    return {"response": 1, "lobby_name": name}


@router.post("/{name}/join")
async def join_game(
    model: LobbyJoinModel,
    name: str = Path(default=..., regex=name_regex),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby == name:
        raise APIException(13)
    if state.online[uuid].lobby is not None:
        raise APIException(12)
    if name not in state.games:
        raise APIException(10)
    lobby = state.games[name]
    if lobby.password != model.password and lobby.password != '':
        raise APIException(15)
    if lobby.max_players == len(lobby.players):
        raise APIException(16)
    await lobby.add_player(uuid)
    state.online[uuid].lobby = name
    return {"response": 1, "lobby_name": name}


@router.post("/{name}/start")
async def start_game(
    name: str = Path(default=..., regex=name_regex),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby != name:
        raise APIException(12)
    lobby = state.games[name]
    if not lobby.players or lobby.players[0] != uuid:
        raise APIException(17)
    if lobby.state != GameState.STATE_NOT_STARTED:
        raise APIException(18)
    c = await lobby.play()
    return {"response": int(c)}


@router.post("/{name}/pause")
async def pause_game(
    name: str = Path(default=..., regex=name_regex),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    uuid = auth_data["uuid"]
    if state.online[uuid].lobby != name:
        raise APIException(12)
    c = await state.games[name].pause()
    return {"response": int(c)}


@router.delete("/{name}/players/{uuid}")
async def kick_player(
    name: str = Path(default=..., regex=name_regex),
    uuid: str = Path(default=...),
    auth_data: typing.Dict[str, str] = Depends(check_token),
):
    client_uuid = auth_data["uuid"]
    if name not in state.games:
        raise APIException(10)
    user = state.online[uuid]
    lobby = state.games[name]
    if uuid == client_uuid:
        user.lobby = None
        await lobby.remove_player(uuid)
        return {"response": 1}
    if not lobby.players or lobby.players[0] != client_uuid:
        raise APIException(8)
    if uuid not in lobby.players:
        raise APIException(18)
    user.lobby = None
    await lobby.remove_player(uuid)
    return {"response": 1}
