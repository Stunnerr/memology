from fastapi import APIRouter, Depends

from ...dependencies.access import check_token
from ...main import state

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(check_token)],
)


@router.get("/")
def get_all():
    return dict([(uuid, user.nickname) for (uuid, user) in state.online.items()])
