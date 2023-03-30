import json
from pathlib import Path
from memology.main import state
from memology.types.exceptions import APIException
from memology.types.pack import Card, Image, Pack
from fastapi import status

from memology.types.state import GlobalState

error = {
    1: (status.HTTP_404_NOT_FOUND, "Invalid username or password"),
    2: (status.HTTP_401_UNAUTHORIZED, "No token provided"),
    3: (status.HTTP_401_UNAUTHORIZED, "Invalid token"),
    4: (status.HTTP_401_UNAUTHORIZED, "Token has expired"),
    5: (status.HTTP_403_FORBIDDEN, "Must be real user"),
    6: (status.HTTP_401_UNAUTHORIZED, "Already logged in"),
    7: (status.HTTP_409_CONFLICT, "User with that name exists"),
    8: (status.HTTP_403_FORBIDDEN, "Access denied"),
    9: (status.HTTP_500_INTERNAL_SERVER_ERROR, "Internal error"),
    10: (status.HTTP_404_NOT_FOUND, "Lobby not found"),
    11: (status.HTTP_409_CONFLICT, "Lobby with that name already exists"),
    12: (status.HTTP_403_FORBIDDEN, "You are in another lobby"),
    13: (status.HTTP_409_CONFLICT, "You are already in that lobby"),
    14: (status.HTTP_403_FORBIDDEN, "You are not in lobby"),
    15: (status.HTTP_403_FORBIDDEN, "Invalid lobby password"),
    16: (status.HTTP_403_FORBIDDEN, "Lobby is full"),
    17: (status.HTTP_403_FORBIDDEN, "You are not admin"),
    18: (status.HTTP_409_CONFLICT, "Game already started"),
    19: (status.HTTP_409_CONFLICT, "Invalid pack id"),
    20: (status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Invalid file type provided"),
    21: (status.HTTP_404_NOT_FOUND, "Invalid card id"),
    30: (status.HTTP_400_BAD_REQUEST, "Passwords do not match"),
    31: (status.HTTP_409_CONFLICT, "New password is equal to old password"),
}


async def load_pack(pid: int, state: GlobalState):
    if pid in state.packs:
        return state.packs[pid]
    pack = await init_pack(pid)
    state.packs[pid] = pack
    return pack


async def init_pack(pid: int):
    cards1 = []
    cards2 = []
    id = 1
    name, tags, author, desc = (
        await state.db.execute_fetchall(
            "SELECT name, tags, author, desc FROM packs WHERE oid=?", [pid]
        )
    )[0]
    for x in Path(f"instance_data/packs/{pid}/cards1").iterdir():
        cards1.append(Card(id=id, img=Image(id=id, path=str(x.absolute()), ext=x.suffix)))
        id += 1
    cards2_json = json.load(open(f"instance_data/packs/{pid}/cards2.json", "r"))
    id = 1
    for x in cards2_json:
        cards2.append(Card(id=id, text=x))
        id += 1
    return Pack(pid, name, tags, author, desc, cards1, cards2)


def get_error(error_code):
    return error[error_code]
