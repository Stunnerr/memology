import typing
from fastapi import HTTPException
from fastapi import APIRouter, Depends

from memology.utils import clear_field, get_error
from ...dependencies.access import check_token
from ...main import state

router = APIRouter(
    prefix="/games",
    tags=["games"],
    dependencies=[Depends(check_token)],
)

@router.get("/")
def get_games():
    return state.games

@router.get("/{name}")
def get_game(name: str):
    name = clear_field(name)
    if name not in state.games:
        raise HTTPException(404, get_error(10))
    return state.games[name]

@router.post("/{name}")
def create_game(name, auth_data: typing.Dict[str, str] = Depends(check_token)):
    if auth_data['auth'] == 0:
        raise HTTPException(403, get_error(6))
    name = clear_field(name)
    if name in state.games:
        raise HTTPException(409, get_error(11))
    state.games[name] = name
    return {"created": 1}