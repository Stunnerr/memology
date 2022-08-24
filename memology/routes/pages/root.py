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
        uuid, auth = (await check_token(token=session)).values()
        return templates.TemplateResponse("main.jinja", {"request": request, "username": state.online[uuid]})
    except:
        return templates.TemplateResponse("start.jinja", {"request": request})