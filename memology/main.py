import aiosqlite
from memology.types.exceptions import APIException
from memology.types.state import GlobalState

state = GlobalState()

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
import uvicorn
from passlib.hash import bcrypt
from uuid import uuid4
from memology import utils
from memology.routes.api import v0 as api_v0
from memology.routes import pages
from memology.routes.ws import websocket

app = FastAPI(debug=True)
app.mount("/static", StaticFiles(directory="memology/static"), name="static")
app.include_router(pages.router)
app.include_router(api_v0.router, prefix="/api")
app.include_router(websocket.router, prefix="/ws")


@app.exception_handler(APIException)
async def apiexc_handler(request: Request, exc: APIException):
    err = utils.get_error(exc.error_id)
    return JSONResponse(
        status_code=err[0],
        content={"error": {"error_code": exc.error_id, "error_desc": err[1]}},
    )


@app.exception_handler(RequestValidationError)
async def pydantic_handler(request: Request, exc: RequestValidationError):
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
    await state.db.commit()
    await state.db.close()
