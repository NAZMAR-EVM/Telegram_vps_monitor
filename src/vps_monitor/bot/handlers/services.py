from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from ...config import get_settings
from ...monitors.systemd import SystemdMonitor
from ...services.systemd import SystemdManager

router = Router()


@router.message(Command("services"))
async def cmd_services(message: Message) -> None:
    settings = get_settings()
    monitor = SystemdMonitor(settings.watched_services)

    await message.answer("\U0001f504 Проверяю сервисы...")

    result = await monitor.check()

    lines = ["\u2699\ufe0f <b>Статус сервисов</b>\n"]
    for service in result.services:
        lines.append(f"{service.emoji} <code>{service.name}</code>: {service.status}")

    if result.failed_count > 0:
        lines.append(f"\n\u26a0\ufe0f <b>Не работает: {result.failed_count}</b>")
    else:
        lines.append("\n\u2705 <b>Все сервисы работают</b>")

    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("restart"))
async def cmd_restart(message: Message, command: CommandObject) -> None:
    settings = get_settings()
    manager = SystemdManager(settings.watched_services)

    if not command.args:
        services_list = ", ".join(f"<code>{s}</code>" for s in settings.watched_services)
        await message.answer(
            "\u2753 Укажите имя сервиса:\n"
            f"/restart &lt;name&gt;\n\n"
            f"Доступные сервисы:\n{services_list}",
            parse_mode="HTML",
        )
        return

    service_name = command.args.strip()

    if not manager.is_allowed(service_name):
        await message.answer(
            f"\u26d4 Сервис <code>{service_name}</code> не в списке разрешённых",
            parse_mode="HTML",
        )
        return

    await message.answer(f"\U0001f504 Перезапускаю <code>{service_name}</code>...", parse_mode="HTML")

    result = await manager.restart_service(service_name)

    if result.success:
        await message.answer(f"\u2705 {result.message}", parse_mode="HTML")
    else:
        await message.answer(f"\u274c {result.message}", parse_mode="HTML")


@router.message(Command("stop"))
async def cmd_stop(message: Message, command: CommandObject) -> None:
    settings = get_settings()
    manager = SystemdManager(settings.watched_services)

    if not command.args:
        await message.answer("\u2753 Укажите имя сервиса: /stop &lt;name&gt;", parse_mode="HTML")
        return

    service_name = command.args.strip()
    result = await manager.stop_service(service_name)

    emoji = "\u2705" if result.success else "\u274c"
    await message.answer(f"{emoji} {result.message}", parse_mode="HTML")


@router.message(Command("start_service"))
async def cmd_start_service(message: Message, command: CommandObject) -> None:
    settings = get_settings()
    manager = SystemdManager(settings.watched_services)

    if not command.args:
        await message.answer("\u2753 Укажите имя сервиса: /start_service &lt;name&gt;", parse_mode="HTML")
        return

    service_name = command.args.strip()
    result = await manager.start_service(service_name)

    emoji = "\u2705" if result.success else "\u274c"
    await message.answer(f"{emoji} {result.message}", parse_mode="HTML")
