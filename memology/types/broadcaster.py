from typing import Dict

from fastapi import WebSocket
from starlette.websockets import WebSocketState


class WebSocketBroadcaster:
    sockets: Dict[str, WebSocket]
    last_ans: Dict[str, int] = {}
    last_id: Dict[str, int] = {}
    wait_id: Dict[str, int] = {}

    async def add_socket(self, uuid: str, socket: WebSocket):
        if uuid in self.sockets and self.sockets[uuid] is not None:
            await self.sockets[uuid].close(1001)
        self.sockets[uuid] = socket

    async def ask(self, uuid, event_id):
        if self.last_id[uuid] == event_id:
            return self.last_ans[uuid]
        self.wait_id = event_id
        self.last_ans = None
        if self.sockets[uuid].client_state == WebSocketState.DISCONNECTED:
            raise ConnectionError("Websocket disconnected")
        await self.sockets[uuid].send_json({"event": {"type": 4, "id": event_id}})
    
    async def send_personal(self, uuid, message):
        if self.sockets[uuid].client_state == WebSocketState.DISCONNECTED:
            raise ConnectionError("Websocket disconnected")
        await self.sockets[uuid].send_json(message)

    def answer(self, uuid, ans):
        event_id = ans["answer"]["event_id"]
        if self.wait_id[uuid] != event_id:
            return
        self.last_ans[uuid] = ans["answer"]["card_id"]
        self.last_id[uuid] = event_id

    async def broadcast(self, message):
        for _, socket in self.sockets.items():
            socket.send_json(message)
