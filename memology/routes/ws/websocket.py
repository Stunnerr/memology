import json
import logging
import typing
from fastapi import APIRouter, Depends, Path, WebSocket

from memology.dependencies.access import check_token
from memology.main import state


router = APIRouter(
    tags=["websocket"], dependencies=[Depends(check_token)], prefix="/ws"
)


@router.websocket("/game")
async def game_ws(
    websocket: WebSocket, auth_data: typing.Dict[str, str] = Depends(check_token)
):
    uuid = auth_data["uuid"]
    lobby_name = state.online[uuid].lobby
    if lobby_name is None:
        await websocket.close(1003)
        return
    await websocket.accept()
    await websocket.send_json(
        {"event": {"type": 0, "id": 0, "game_data": state.games[lobby_name].game.get_data(uuid)}}
    )
    logging.info(f"Socket from {uuid} connected")
    await state.games[lobby_name].broadcaster.add_socket(uuid, websocket)
    while True:
        try:
            msg = await websocket.receive_text()
            try:
                ans = json.loads(msg)
                if "answer" not in ans:
                    continue
                if all(k in ans['answer'].keys() for k in ["event_id", "card_id"]):
                    continue
            except ValueError:
                await websocket.send_text("_pong")
                continue
            state.games[lobby_name].broadcaster.answer(uuid, ans)
        except:
            logging.info(f"Socket from {uuid} disconnected")
            return
