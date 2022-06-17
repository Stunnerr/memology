import asyncio
import typing
from starlette.websockets import WebSocket, WebSocketState
from starlette.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse, RedirectResponse
from memology import utils
from memology.types import GameState, Memology, Player, User
from fastapi import Cookie, FastAPI, Form, Request
from memology.exceptions import *
from passlib.hash import bcrypt
from datetime import datetime
from uuid import uuid4
from jose import jwt
import aiosqlite
import uvicorn

SECRET_KEY = bcrypt.hash(str(uuid4()))
ALGORITHM = "HS256"

app = FastAPI(debug=True)
templates = Jinja2Templates(directory="memology/templates")
game = Memology()
users_db: aiosqlite.Connection = None
packs_db: aiosqlite.Connection = None


async def verify_token(token):
    if token is None:
        raise ValueError("No token provided.")
    decoded = jwt.decode(token, SECRET_KEY, ALGORITHM)
    if not isinstance(decoded, dict):
        raise ValueError("Invalid token.")
    if "uuid" not in decoded:
        raise ValueError("Invalid token.")
    if datetime.now().timestamp() > decoded["exp_ts"]:
        raise TimeoutError("Token has expired.")
    uuid = decoded["uuid"]
    auth = decoded["auth"]
    if uuid not in game.users.keys():
        raise ValueError("Invalid token.")
    return uuid, auth



@app.get("/api/v0/login")
async def login_get(username: str, password: str = None):
    return await login(username, password)

@app.post("/api/v0/login")
async def login_post(username: str = Form(None), password: str = Form(None)):
    return await login(username, password)

async def login(username: str, password: str = None):
    anon = not password
    if not anon:
        cursor = await users_db.execute(
            "SELECT * FROM users WHERE username=(?)", (username.lower(),)
        )
        row = await cursor.fetchone()
        if row is None or not bcrypt.verify(password, row[2]):
            return {"success": 0, "error": "Invalid username or password."}
    uuid = uuid4().hex if anon else row[0]
    ts = datetime.now().timestamp()
    token = jwt.encode(
        {"uuid": uuid, "exp_ts": ts + 1209600, "auth": int(not anon)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    game.users[uuid] = User(username, True)
    resp = JSONResponse({"success": 1, "token": token})
    resp.set_cookie(key="token", value=token)
    return resp


@app.get("/api/v0/register")
async def register(username: str, password: str):
    username = username.lower()
    cursor = await users_db.execute("SELECT * FROM users WHERE username=?", (username,))
    accounts = await cursor.fetchall()
    print(accounts)
    if len(accounts) > 0:
        return {"success": 0, "error": "User with that name already exists."}
    uuid = uuid4().hex
    cursor = await cursor.execute(
        "INSERT INTO users VALUES(?, ?, ?, 'user', 0)",
        (uuid, username, bcrypt.hash(password)),
    )
    await cursor.close()
    await users_db.commit()
    ts = datetime.now().timestamp()
    token = jwt.encode(
        {"uuid": uuid, "exp_ts": ts + 1209600, "auth": 1}, SECRET_KEY, algorithm=ALGORITHM
    )
    resp = JSONResponse({"success": 1, "token": token})
    resp.set_cookie(key="token", value=token)
    return resp


@app.get("/api/v0/getLobbyList")
async def lobbies(token: typing.Optional[str] = Cookie(None)):
    try:
        await verify_token(token)
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}
    return {"success": 1, "lobbies": list(game.get_lobby_list())}

@app.post("/api/v0/setLobbyPack")
async def set_lobby_pack(pack_id: str = Form(), token: typing.Optional[str] = Cookie(None)):
    try:
        uuid, _ = await verify_token(token)
        lobby = game.get_lobby(game.users[uuid].lobby_name)
        if lobby.admin != uuid:
            raise ValueError("Access denied.")
        
        cursor = await users_db.execute(
            "SELECT * FROM packs WHERE uid=(?)", (pack_id.lower(),)
        )
        row = await cursor.fetchone()
        if row is None:
            raise ValueError("Pack with that id does not exist.")
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}

@app.post("/api/v0/start")
async def start_game(token: typing.Optional[str] = Cookie(None)):
    try:
        uuid, _ = await verify_token(token)
        lobby = game.get_lobby(game.users[uuid].lobby_name)
        if lobby.admin == uuid:
            lobby.start_game()
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}
    return {
        "success": 1,
    }

@app.get("/api/v0/getLobby")
async def get_lobby(lobby_name: str, token: typing.Optional[str] = Cookie(None)):
    try:
        await verify_token(token)
        lobby = game.get_lobby(lobby_name)
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}
    return {
        "success": 1,
        "lobby": {
            "users": await utils.serialize(lobby.players.values()),
            "judge_uuid": lobby.players[lobby.game.judge],
            "admin_uuid": lobby.players[lobby.admin],
            "game_state": lobby.game.state if lobby.game else 0,
        },
    }

@app.post("/api/v0/leaveLobby")
async def join(token: typing.Optional[str] = Cookie(None)):
    try:
        uuid, _ = await verify_token(token)
        
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}


@app.post("/api/v0/joinLobby")
async def join(lobby_name: str = Form(), role : str = Form(), token: typing.Optional[str] = Cookie(None)):
    try:
        uuid, _ = await verify_token(token)
        game.join_lobby(lobby_name, uuid, role)
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}
    return {"success": 1}

@app.post("/api/v0/createLobby")
async def create_lobby(name: str = Form(), token: typing.Optional[str] = Cookie(None)):
    try:
        uuid, auth = await verify_token(token)
        if not auth:
            return {"success": 0, "error": "Only registered users can create lobbies."}
        game.create_lobby(name, uuid)
    except ValueError as e:
        return {"success": 0, "error": str(e)}
    except TimeoutError as e:
        return {"success": 0, "error": str(e)}
    return {"success": 1, "lobby_name": name}

class Pages:
    @app.get("/")
    async def root(request: Request, token: typing.Optional[str] = Cookie(None)):
        try:
            uuid, auth = await verify_token(token)
            if auth:
                return templates.TemplateResponse("main.jinja", {"request": request, "username": game.users[uuid]})
            else:
                return templates.TemplateResponse("main.jinja", {"request": request, "username": game.users[uuid]})
        except:
            return templates.TemplateResponse("login.jinja", {"request": request})


    @app.get("/game/{name}")
    async def game(request: Request, name: str, token: typing.Optional[str] = Cookie(None)):
        try:
            uuid, auth = await verify_token(token)
            return templates.TemplateResponse("game.jinja", {"request": request, "username": game.users[uuid], "name": name})
        except:
            return RedirectResponse("/")

async def ws_syncer(websocket: WebSocket, uuid: str):
    lobby_game = game.lobbies[game.users[uuid].lobby_name].game
    prev_number = -1
    while websocket.client_state == WebSocketState.CONNECTED:
        if prev_number == lobby_game.event_number:
            await asyncio.sleep(0.5)
            continue
        event_time = lobby_game.timer_start
        wait_time = lobby_game.timer_time
        state = lobby_game.state
        table = await utils.serialize(lobby_game.table)
        hand = await utils.serialize(lobby_game.players[uuid].hand)
        meme = lobby_game.current_meme
        event = {
            "event_type": "sync",
            "event_data": {
                "timer": {"timer_start": event_time, "timer_time": wait_time},
                "game_state": state,
                "hand": hand,
            },
        }
        if state == GameState.PLAYERS_CHOOSING or state == GameState.JUDGE_CHOOSING:
            event["event_data"]["current_meme"] = meme
            event["event_data"]["table"] = table
        if state == GameState.ROUND_END:
            event["event_data"]["current_meme"] = meme
            event["event_data"]["won_card"] = meme
        await websocket.send_json()


async def ws_query(websocket: WebSocket, player: Player):
    while websocket.client_state == WebSocketState.CONNECTED:
        q = player.get_question()
        if q is not None:
            await websocket.send_json(
                {
                    "event_type": "ask",
                    "event_data": {"type": q[0], "cards": await utils.serialize(q[1])},
                }
            )
            try:
                ans = await websocket.receive_json()
                assert isinstance(ans, dict)
                assert "chosen" in ans
            except:
                await websocket.close(1007)
            player.chosen_card = next([x for x in q[1] if x.uid == ans["chosen"]])
        await asyncio.sleep(0.5)


@app.websocket("/api/v0/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    resp_json = await websocket.receive_json()
    try:
        assert isinstance(resp_json, dict)
        assert "token" in resp_json.keys()
        uuid = verify_token(resp_json["token"])
    except:
        await websocket.close(1008)
    if uuid not in game.users:
        await websocket.close(1002)
    player = game.lobbies[game.users[uuid].lobby_name].game.players[uuid]
    await websocket.send_json(
        {"event_type": "conn_report", "event_data": {"connected": 1}}
    )
    await asyncio.gather(ws_query(websocket, player), ws_syncer(websocket, uuid))

@app.get("/debug")
async def debug_route(request: Request, debug: typing.Optional[str] = Cookie(None)):
    return templates.TemplateResponse("debug.html", {"request": request})

@app.on_event("startup")
async def startup():
    global users_db, packs_db
    users_db = await aiosqlite.connect("instance_data/users.db")
    packs_db = await aiosqlite.connect("instance_data/packs.db")

@app.on_event("shutdown")
async def shutdown():
    global users_db, packs_db
    await users_db.close()
    await packs_db.close()

app.mount("/packs", StaticFiles(directory="instance_data/packs"), "packs")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
