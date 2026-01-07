from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from ...database.repository import AlertRepository
from ...config import get_settings
from ...monitors.network import NetworkMonitor
from ...monitors.speedtest import SpeedTestMonitor

router = Router()


@router.message(Command("alerts"))
async def cmd_alerts(message: Message, command: CommandObject) -> None:
    limit = 10
    if command.args:
        try:
            limit = int(command.args.strip())
            limit = min(max(limit, 1), 50)
        except ValueError:
            pass

    alerts = await AlertRepository.get_recent(limit)

    if not alerts:
        await message.answer("\u2705 <b>Алертов пока нет</b>", parse_mode="HTML")
        return

    lines = [f"\U0001f514 <b>Последние {len(alerts)} алертов</b>\n"]

    for alert in alerts:
        time_str = alert.created_at.strftime("%d.%m %H:%M")
        lines.append(
            f"\u26a0\ufe0f <b>{alert.monitor_name}</b> [{time_str}]\n"
            f"   {alert.value:.1f}% (порог: {alert.threshold}%)"
        )

    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("ping"))
async def cmd_ping(message: Message) -> None:
    settings = get_settings()
    monitor = NetworkMonitor(settings.ping_hosts)

    await message.answer("\U0001f504 Проверяю сеть...")

    result = await monitor.check()

    lines = ["\U0001f310 <b>Проверка сети</b>\n"]
    for ping_result in result.ping_results:
        lines.append(ping_result.format())

    if result.failed_count > 0:
        lines.append(f"\n\u26a0\ufe0f <b>Недоступно: {result.failed_count}</b>")
    else:
        lines.append("\n\u2705 <b>Все хосты доступны</b>")

    interfaces = NetworkMonitor.get_interfaces_info()
    active_interfaces = [i for i in interfaces if i["is_up"] and i["addresses"]]

    if active_interfaces:
        lines.append("\n\n<b>Сетевые интерфейсы:</b>")
        for iface in active_interfaces[:5]:
            addrs = [a["address"] for a in iface["addresses"] if a["family"] == "AF_INET"]
            if addrs:
                lines.append(f"• {iface['name']}: {', '.join(addrs)}")

    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("speedtest"))
async def cmd_speedtest(message: Message) -> None:
    msg = await message.answer(
        "🚀 <b>Запускаю speedtest...</b>\n\n"
        "⏳ Это может занять 20-40 секунд",
        parse_mode="HTML",
    )

    result = await SpeedTestMonitor.run()

    await msg.edit_text(
        f"🚀 <b>Speedtest результаты</b>\n\n{result.format()}",
        parse_mode="HTML",
    )
