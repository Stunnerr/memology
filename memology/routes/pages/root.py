from fastapi import APIRouter, Cookie, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from memology.dependencies.access import check_token
from memology.main import state

templates = Jinja2Templates(directory="memology/templates")
router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def main_page(request: Request, session: str | None = Cookie(None)):
    try: 
        uuid, auth = (await check_token(session)).values()
        if state.online[uuid].lobby is None:
            return templates.TemplateResponse("main.jinja", {"request": request, "username": state.online[uuid]})
        return templates.TemplateResponse("game.jinja", {"request": request, "lobby_name": state.online[uuid].lobby})
    except:
        res = templates.TemplateResponse("start.jinja", {"request": request})
        res.delete_cookie("session")
        return res