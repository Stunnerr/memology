from memology.types.state import State
state = State()

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as SHTTPException
import uvicorn
import json
from passlib.hash import bcrypt
from uuid import uuid4
from .routes.api import games

app = FastAPI(debug=True)

@app.exception_handler(SHTTPException)
async def exc_handler(request: Request, exc: SHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )

def main():
    app.include_router(games.router)
    uvicorn.run(app, host="0.0.0.0", port=8000)
    state.SECRET_KEY = bcrypt.hash(str(uuid4()))
    state.ALGORITHM = "HS256"
