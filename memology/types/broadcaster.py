from typing import Dict

from fastapi import WebSocket
from starlette.websockets import WebSocketState


class WebSocketBroadcaster:
    sockets: Dict[str, WebSocket]
    last_ans: Dict[str, int]
    last_id: Dict[str, int]
    wait_id: Dict[str, int]

    def __init__(self):
        self.sockets = {}
        self.last_ans = {}
        self.last_id = {}
        self.wait_id = {}

    async def add_socket(self, uuid: str, socket: WebSocket | None):
        if uuid in self.sockets and self.sockets[uuid] is not None:
            try:
                await self.sockets[uuid].close(1001)
            except:
                pass
        self.sockets[uuid] = socket
        self.wait_id[uuid] = None

    async def ask(self, uuid, event_id):
        if self.last_id.get(uuid, None) == event_id:
            return self.last_ans[uuid]
        if self.wait_id.get(uuid, None) != event_id:
            await self.sockets[uuid].send_json({"event": {"type": 4, "id": event_id}})
            self.wait_id[uuid] = event_id
            self.last_ans[uuid] = None

    async def send_personal(self, uuid, message):
        await self.sockets[uuid].send_json(message)

    def answer(self, uuid, ans):
        event_id = ans["answer"]["event_id"]
        if self.wait_id.get(uuid, None) != event_id:
            return
        self.last_ans[uuid] = ans["answer"]["card_id"]
        self.last_id[uuid] = event_id

    async def broadcast(self, message):
        for _, socket in self.sockets.items():
            await socket.send_json(message)
