from struct import pack
from typing import Dict
from fastapi import APIRouter, Depends
from fastapi.exceptions import HTTPException
from fastapi.responses import FileResponse, PlainTextResponse

from memology.dependencies.access import check_token
from memology.main import state
from memology.utils import create_pack

router = APIRouter(prefix="/packs", tags=["packs"], dependencies=[Depends(check_token)])

@router.get("/{pid}")
async def get_pack(pid: int):
    if pid in state.packs:
        pack = state.packs[pid]
        return {"name": pack.name}
    pack = create_pack(pid)
    state.packs[pid] = pack
    return {"name": pack.name}

@router.get("/{pid}/cards{c}/{cid}")
async def get_card(pid: int, c: int, cid: int):
    if c not in [1, 2]:
        raise HTTPException(404)
    if pid not in state.packs:
        state.packs[pid] = create_pack(pid)
    pack = state.packs[pid]
    if c == 1:
        return FileResponse(
            f"instance_data/packs/{pid}/cards1/{pack.cards1[cid].path}",
            filename=f"pack{pid}_card1_{cid}",
        )
    else:
        return PlainTextResponse(pack.cards2[cid].text)
