from passlib.hash import bcrypt
from fastapi import APIRouter, Depends
from memology.dependencies.access import check_auth
from memology.types.exceptions import APIException
from memology.types.models import ChangeNicknameModel, ChangePasswordModel
from memology.main import state

router = APIRouter(prefix="/account", tags=["account"])


@router.put("/password")
async def change_password(
    password_model: ChangePasswordModel, auth_data=Depends(check_auth)
):
    uuid = auth_data["uuid"]
    old_password, new_password = password_model.dict().values()
    row = await state.db.execute_fetchall(
        "SELECT pwdhash FROM users WHERE uuid=?", [uuid]
    )
    cur_password = row[0][0]
    if not bcrypt.verify(old_password, cur_password):
        raise APIException(30)
    if old_password == new_password:
        raise APIException(31)
    await state.db.execute("UPDATE users SET pwdhash=? WHERE uuid=?", [bcrypt.hash(new_password), uuid])
    await state.db.commit()
    return {"response": 1}


@router.put("/nickname")
async def change_nickname(
    nickname_model: ChangeNicknameModel, auth_data=Depends(check_auth)
):
    uuid = auth_data["uuid"]
    new_nickname = nickname_model.nickname.strip()
    state.online[uuid].nickname = new_nickname
    await state.db.execute("UPDATE users SET nickname=? WHERE uuid=?", [new_nickname, uuid])
    await state.db.commit()
    return {"response": 1}
