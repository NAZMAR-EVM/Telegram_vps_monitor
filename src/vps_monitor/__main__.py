import asyncio
import logging
import sys

from .config import get_settings
from .database.db import init_db, close_db
from .bot.bot import create_bot, create_dispatcher
from .monitors.cpu import CPUMonitor
from .monitors.memory import MemoryMonitor
from .monitors.disk import DiskMonitor
from .monitors.systemd import SystemdMonitor
from .monitors.network import NetworkMonitor
from .services.alerter import Alerter
from .services.scheduler import MonitorScheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


async def main() -> None:
    logger.info("Starting VPS Monitor Bot...")

    settings = get_settings()

    await init_db(settings.db_path)
    logger.info(f"Database initialized at {settings.db_path}")

    bot = create_bot(settings.bot_token)
    dp = create_dispatcher(settings.admin_id)

    monitors = [
        CPUMonitor(settings.cpu_threshold),
        MemoryMonitor(settings.memory_threshold),
        DiskMonitor(settings.disk_threshold),
    ]

    systemd_monitor = None
    if settings.watched_services:
        systemd_monitor = SystemdMonitor(settings.watched_services)
        logger.info(f"Monitoring services: {settings.watched_services}")

    network_monitor = None
    if settings.ping_hosts:
        network_monitor = NetworkMonitor(settings.ping_hosts)
        logger.info(f"Monitoring hosts: {settings.ping_hosts}")

    alerter = Alerter(bot, settings.admin_id, settings.alert_cooldown)

    scheduler = MonitorScheduler(
        monitors=monitors,
        systemd_monitor=systemd_monitor,
        network_monitor=network_monitor,
        alerter=alerter,
        interval=settings.check_interval,
    )

    scheduler.start()
    logger.info(f"Scheduler started (interval: {settings.check_interval}s)")

    try:
        await bot.send_message(
            settings.admin_id,
            "\u2705 <b>VPS Monitor запущен!</b>\n\n"
            f"Интервал проверки: {settings.check_interval}с\n"
            f"Пороги: CPU {settings.cpu_threshold}%, RAM {settings.memory_threshold}%, Disk {settings.disk_threshold}%\n\n"
            "Отправьте /status для проверки состояния",
            parse_mode="HTML",
        )
    except Exception as e:
        logger.warning(f"Could not send startup message: {e}")

    try:
        logger.info("Starting polling...")
        await dp.start_polling(bot)
    finally:
        scheduler.stop()
        await close_db()
        await bot.session.close()
        logger.info("Bot stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
