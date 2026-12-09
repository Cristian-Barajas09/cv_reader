"""dependencies for websockets"""

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        # Mapea un canal/room/job_id a las conexiones activas
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, channel: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.setdefault(channel, []).append(websocket)

    def disconnect(self, channel: str, websocket: WebSocket) -> None:
        conns = self.active_connections.get(channel, [])
        if websocket in conns:
            conns.remove(websocket)
        if not conns and channel in self.active_connections:
            del self.active_connections[channel]

    async def send_to_channel(self, channel: str, payload: dict) -> None:
        conns = list(self.active_connections.get(channel, []))
        stale: list[WebSocket] = []


        for ws in conns:
            try:
                print('send_channel', channel, payload)
                await ws.send_json(payload)
            except Exception as exception:
                print(exception)
                stale.append(ws)

        for ws in stale:
            self.disconnect(channel, ws)

manager = ConnectionManager()

def get_connection_manager():
    """Connection manager"""

    return manager
