import json
from fastapi import APIRouter, Depends, Path, WebSocket

from memology.dependencies.access import check_token
from memology.main import state


router = APIRouter(
    prefix="/websocket", tags=["websocket"], dependencies=[Depends(check_token)]
)


@router.websocket_route("/game/{name}")
async def game_ws(websocket: WebSocket, auth_data=Depends(check_token)):
    uuid = auth_data["uuid"]
    lobby_name = state.online[uuid].lobby
    if lobby_name is None:
        await websocket.close(1003)
        return
    await websocket.accept()
    await websocket.send_json({"event": {
        "type": 0,
        "game_data": state.games[lobby_name].game.data()
    }})
    state.games[lobby_name].broadcaster.add_socket(uuid, websocket)
    while True:
        try:
            msg = await websocket.receive_text()
            try:
                ans = json.loads(msg)
            except ValueError:
                await websocket.send_text("_pong")
                continue
            state.games[lobby_name].broadcaster.answer(uuid, ans)
        except:
            return