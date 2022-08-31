from typing import List
from fastapi import APIRouter, Depends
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


@router.get("/")
def get_all():
    return {"users": dict([(uuid, user.nickname) for (uuid, user) in state.online.items()])}

@router.post("/")
def get_list(users: UsersModel):
    return dict([(uuid, state.online[uuid].nickname) for uuid in users.ids])