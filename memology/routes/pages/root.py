from fastapi import APIRouter, Cookie, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from memology.dependencies.access import check_token
from memology.main import state
from memology.types.exceptions import APIException

templates = Jinja2Templates(directory="memology/templates")
router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def main_page(request: Request, session: str | None = Cookie(None)):
    try:
        uuid, auth = (await check_token(session)).values()
        user = state.online[uuid]
        if user.lobby is None:
            return templates.TemplateResponse(
                "main.jinja", {"request": request, "user": user}
            )
        return templates.TemplateResponse(
            "game.jinja",
            {
                "request": request,
                "user": user,
                "game": state.games[user.lobby].to_dict(),
            },
        )
    except APIException:
        res = templates.TemplateResponse("start.jinja", {"request": request})
        res.delete_cookie("session")
        res.delete_cookie("token")
        return res


@router.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request, session: str | None = Cookie(None)):
    try:
        uuid, auth = (await check_token(session)).values()
        user = state.online[uuid]
        if not user.auth:
            return RedirectResponse(request.base_url)
        return templates.TemplateResponse(
            "settings.jinja",
            {
                "request": request,
                "user": user,
            },
        )
    except APIException:
        res = templates.TemplateResponse("start.jinja", {"request": request})
        res.delete_cookie("session")
        res.delete_cookie("token")
        return res


@router.get("/packs", response_class=HTMLResponse)
async def packs_page(request: Request, session: str | None = Cookie(None)):
    try:
        uuid, auth = (await check_token(session)).values()
        user = state.online[uuid]
        if not user.auth:
            return RedirectResponse(request.base_url)
        return templates.TemplateResponse(
            "packs.jinja",
            {
                "request": request,
                "user": user,
            },
        )
    except APIException:
        res = templates.TemplateResponse("start.jinja", {"request": request})
        res.delete_cookie("session")
        res.delete_cookie("token")
        return res
