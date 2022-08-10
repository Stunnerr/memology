from fastapi import APIRouter, Depends

from memology.dependencies.access import check_token
from memology.main import state

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(check_token)],
)


@router.get("/")
def get_all():
    return dict([(uuid, user.nickname) for (uuid, user) in state.online.items()])
