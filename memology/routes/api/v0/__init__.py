from fastapi import APIRouter
from . import auth, games, packs, users

router = APIRouter(prefix="/v0", tags=["API v0"])

router.include_router(auth.router)
router.include_router(games.router)
router.include_router(packs.router)
router.include_router(users.router)