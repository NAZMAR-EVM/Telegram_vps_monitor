from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from .handlers import get_main_router
from .middlewares.auth import AdminOnlyMiddleware


def create_bot(token: str) -> Bot:
    return Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher(admin_id: int) -> Dispatcher:
    dp = Dispatcher()

    dp.message.middleware(AdminOnlyMiddleware(admin_id))

    main_router = get_main_router()
    dp.include_router(main_router)

    return dp
