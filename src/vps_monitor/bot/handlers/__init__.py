from aiogram import Router
from .status import router as status_router
from .services import router as services_router
from .alerts import router as alerts_router


def get_main_router() -> Router:
    router = Router()
    router.include_router(status_router)
    router.include_router(services_router)
    router.include_router(alerts_router)
    return router
