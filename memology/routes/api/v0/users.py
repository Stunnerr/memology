from typing import List
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from memology.dependencies.access import check_token
from memology.main import state

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(check_token)],
)


class UsersModel(BaseModel):
    ids: List[str]


@router.get("/online")
def get_all(real: bool = Query(False)):
    return {
        "users": dict(
            [
                (uuid, user.nickname)
                for (uuid, user) in state.online.items()
                if user.auth == bool(real)
            ]
        )
    }


@router.post("/")
async def get_list(users: UsersModel):
    ret = {}
    for uuid in users.ids:
        try:
            ret[uuid] = state.online[uuid].nickname
        except KeyError:
            cursor = await state.db.execute(
                "SELECT username, nickname FROM users WHERE uuid=?", [uuid]
            )
            row = await cursor.fetchone()
            if not row:
                ret[uuid] = row[1] or row[0]
    return ret
