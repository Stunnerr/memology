import aiosqlite
from memology.types.state import GlobalState

state = GlobalState()

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as SHTTPException
from fastapi.staticfiles import StaticFiles
import uvicorn
from passlib.hash import bcrypt
from uuid import uuid4
from .routes.api import games
from .routes.api import auth
from .routes.pages import root
from memology.routes.ws import websocket

app = FastAPI(debug=True)
app.include_router(games.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(websocket.router)
@app.exception_handler(SHTTPException)
async def exc_handler(request: Request, exc: SHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )


@app.exception_handler(RequestValidationError)
async def exc_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": exc.errors()[0]},
    )


def main():
    uvicorn.run(app, host="0.0.0.0", port=8000)


@app.on_event("startup")
async def startup():
    state.SECRET_KEY = bcrypt.hash(str(uuid4()))
    state.ALGORITHM = "HS256"
    state.db = await aiosqlite.connect("instance_data/memology.db")


@app.on_event("shutdown")
async def shutdown():
    await state.db.close()
