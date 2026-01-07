from datetime import datetime
from aiogram import Bot
from ..monitors.base import MetricResult
from ..database.models import Alert
from ..database.repository import AlertRepository


class Alerter:
    def __init__(self, bot: Bot, chat_id: int, cooldown: int = 300):
        self.bot = bot
        self.chat_id = chat_id
        self.cooldown = cooldown
        self._last_alerts: dict[str, datetime] = {}

    async def send_alert(self, result: MetricResult) -> bool:
        if not result.is_alert:
            return False

        if self._is_on_cooldown(result.name):
            return False

        alert = Alert(
            id=None,
            monitor_name=result.name,
            value=result.value,
            threshold=result.threshold,
            message=result.message,
            created_at=datetime.now(),
        )
        await AlertRepository.create(alert)

        message = self._format_alert_message(result)
        await self.bot.send_message(self.chat_id, message, parse_mode="HTML")

        self._last_alerts[result.name] = datetime.now()
        return True

    async def send_service_alert(self, message: str) -> None:
        await self.bot.send_message(
            self.chat_id,
            f"\u26a0\ufe0f <b>Systemd Alert</b>\n\n{message}",
            parse_mode="HTML",
        )

    async def send_network_alert(self, message: str) -> None:
        await self.bot.send_message(
            self.chat_id,
            f"\U0001f310 <b>Network Alert</b>\n\n{message}",
            parse_mode="HTML",
        )

    def _is_on_cooldown(self, name: str) -> bool:
        if name not in self._last_alerts:
            return False
        elapsed = (datetime.now() - self._last_alerts[name]).total_seconds()
        return elapsed < self.cooldown

    @staticmethod
    def _format_alert_message(result: MetricResult) -> str:
        return (
            f"\u26a0\ufe0f <b>ALERT: {result.name}</b>\n\n"
            f"\U0001f4ca Значение: <code>{result.value:.1f}%</code>\n"
            f"\U0001f6a8 Порог: <code>{result.threshold}%</code>\n\n"
            f"{result.message}"
        )
