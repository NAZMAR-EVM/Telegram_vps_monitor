from typing import Any, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import Message


class AdminOnlyMiddleware(BaseMiddleware):
    def __init__(self, admin_id: int):
        self.admin_id = admin_id

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        if event.from_user and event.from_user.id != self.admin_id:
            await event.answer(
                "\u26d4 У вас нет доступа к этому боту.\n"
                f"Ваш ID: <code>{event.from_user.id}</code>",
                parse_mode="HTML",
            )
            return None
        return await handler(event, data)
