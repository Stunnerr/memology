from fastapi import APIRouter
from . import root

router = APIRouter(tags=["Pages"])

router.include_router(root.router)
