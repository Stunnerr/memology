import json
import os
from pathlib import Path
from time import time
from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.exceptions import HTTPException
import aiofiles
from hashlib import sha256

from memology.dependencies.access import check_token, check_auth
from memology.main import state
from memology.types.models import PackModel, SearchModel
from memology.types.pack import Card, Image
from memology.utils import load_pack
from memology.types.exceptions import APIException

router = APIRouter(prefix="/packs", tags=["packs"])


@router.post("/", dependencies=[Depends(check_token)])
async def search_packs(search: SearchModel):
    query, author, sort, offset, count = search.dict().values()
    sort = search.sort
    packs = await state.db.execute_fetchall(
        f"SELECT oid, name, tags, author, desc, games FROM packs \
            WHERE ''='' {'AND (author=:author)' if author else ''} \
            {'AND (packs MATCH :query)' if query else ''} \
            ORDER BY {sort.field.name} {sort.order.name} \
            LIMIT :offset, :count",
        dict(
            query=query,
            author=author,
            offset=offset,
            count=count,
        ),
    )
    return [
        dict(id=id, name=name, tags=tags, author=author, desc=desc, games=games)
        for (id, name, tags, author, desc, games) in packs
    ]


@router.get("/{pid}", dependencies=[Depends(check_token)])
async def get_pack(pid: int):
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    return {
        "name": pack.name,
        "tags": pack.tags,
        "author": pack.author,
        "description": pack.desc,
        "cnt_1": len(pack.cards1),
        "cnt_2": len(pack.cards2),
    }


@router.get("/{pid}/cards1/{cid}", dependencies=[Depends(check_token)])
async def get_image_card(pid: int, cid: int):
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    cid -= 1
    if len(pack.cards1) < cid:
        raise APIException(21)
    return FileResponse(
        pack.cards1[cid].img.path,
        headers={"Content-Disposition": "inline"},
        filename=f"pack{pid}_card{cid + 1}{pack.cards1[cid].img.ext}",
    )


@router.get("/{pid}/cards2/{cid}", dependencies=[Depends(check_token)])
async def get_text_card(pid: int, cid: int):
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    if len(pack.cards2) < cid:
        raise APIException(21)
    cid -= 1
    return PlainTextResponse(pack.cards2[cid].text)


@router.delete("/{pid}/cards{c}/{cid}", dependencies=[Depends(check_auth)])
async def delete_card(pid: int, c: int, cid: int):
    if c not in [1, 2]:
        raise HTTPException(404)
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    cid -= 1
    if c:
        async with aiofiles.open(
            f"instance_data/packs/{pid}/cards2.json", "r+"
        ) as cards_json:
            j: list = json.loads(await cards_json.readline())
            j.remove(pack.cards2[cid].text)
            await cards_json.seek(0)
            await cards_json.write(json.dumps(j))
    else:
        os.remove(pack.cards1[cid].img.path)
        return {"response": 1}


@router.post("/new")
async def create_pack(pack_data: PackModel, auth_data=Depends(check_auth)):
    uuid = auth_data["uuid"]
    pid = (
        await state.db.execute_insert(
            "INSERT INTO packs(name, tags, author, desc, games) VALUES(?, ?, ?, ?, 0)",
            [pack_data.name, json.dumps(pack_data.tags), uuid, pack_data.desc],
        )
    )[0]
    os.makedirs(f"instance_data/packs/{pid}/cards1", exist_ok=True)
    Path(f"instance_data/packs/{pid}/cards2.json").write_text("[]")
    await state.db.commit()
    return {"response": 1, "id": pid}


@router.put("/{pid}")
async def update_pack(pid: int, pack_data: PackModel, auth_data=Depends(check_auth)):
    uuid = auth_data["uuid"]
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    if pack.author != uuid:
        raise APIException(8)
    pack_dict = pack_data.dict()
    name, tags, desc = pack_dict.values()
    fields = (pid,) + tuple(filter(lambda x: pack_dict[x] is not None, pack_dict))
    values = tuple(x + "=:" + x for x in fields)
    await state.db.execute(
        f"UPDATE INTO packs{fields} SET {values} WHERE oid=:pid",
        dict(name=name, tags=tags, desc=desc, pid=pid),
    )
    pack.name = name
    pack.tags = tags
    pack.desc = desc
    await state.db.commit()
    return {"response": 1}


@router.get("/{pid}/icon")
async def get_icon(pid: int):
    logo_jpg = f"instance_data/packs/{pid}/logo.jpg"
    logo_png = f"instance_data/packs/{pid}/logo.png"
    logo_default = f"instance_data/default.jpg"
    if os.path.exists(logo_jpg):
        return FileResponse(
            logo_jpg,
            filename=f"logo{pid}.jpg",
        )
    elif os.path.exists(logo_png):
        return FileResponse(
            logo_png,
            filename=f"logo{pid}.png",
        )
    return FileResponse(
        logo_default,
        filename=f"logo{pid}.jpg",
    )


@router.post("/{pid}/icon")
async def set_icon(
    pid: int, file: UploadFile = File(...), auth_data=Depends(check_auth)
):
    uuid = auth_data["uuid"]
    if file.content_type not in ("image/png", "image/jpeg"):
        raise APIException(20)
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    if pack.author != uuid:
        raise APIException(8)
    ext = file.filename.split(".")[-1]  # file extension
    ext = "jpg" if ext == "jpeg" else ext
    Path(f"instance_data/packs/{pid}/logo.png").unlink(True)
    Path(f"instance_data/packs/{pid}/logo.jpg").unlink(True)
    async with aiofiles.open(
        f"instance_data/packs/{pid}/logo.{ext}", "w"
    ) as saved_file:
        while content := await file.read(4096):
            await saved_file.write(content)
    return {"response": 1}


@router.post("/{pid}/cards1/add")
async def add_card1(
    pid: int, file: UploadFile = File(...), auth_data=Depends(check_auth)
):
    uuid = auth_data["uuid"]
    if file.content_type not in ("image/png", "image/jpeg"):
        raise APIException(20)
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    if pack.author != uuid:
        raise APIException(8)
    ext = file.filename.split(".")[-1]  # file extension
    name = f"instance_data/packs/{pid}/cards1/{sha256(str(time()).encode()).hexdigest()[:16]}.{ext}"
    async with aiofiles.open(name, "wb") as saved_file:
        while content := await file.read(4096):
            await saved_file.write(content)
    pack.cards1.append(Card(img=Image(id=len(pack.cards1), path=name, ext=ext)))
    return {"response": 1}


@router.post("/{pid}/cards2/add")
async def add_card2(pid: int, card: str, auth_data=Depends(check_auth)):
    uuid = auth_data["uuid"]
    try:
        pack = await load_pack(pid, state)
    except:
        raise APIException(19)
    if pack.author != uuid:
        raise APIException(8)
    async with aiofiles.open(
        f"instance_data/packs/{pid}/cards2.json", "r+"
    ) as cards_json:
        j = json.loads(await cards_json.readline())
        j.append(card)
        await cards_json.seek(0)
        await cards_json.write(json.dumps(j))
    return {"response": 1}
