from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from ...monitors.cpu import CPUMonitor
from ...monitors.memory import MemoryMonitor
from ...monitors.disk import DiskMonitor

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "\U0001f916 <b>VPS Monitor Bot</b>\n\n"
        "Доступные команды:\n"
        "/status - текущие метрики сервера\n"
        "/services - статус systemd сервисов\n"
        "/restart &lt;name&gt; - перезапуск сервиса\n"
        "/alerts [N] - последние N алертов\n"
        "/ping - проверка сети\n"
        "/speedtest - тест скорости интернета\n"
        "/help - справка",
        parse_mode="HTML",
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "\U0001f4d6 <b>Справка</b>\n\n"
        "<b>Мониторинг:</b>\n"
        "• CPU, RAM, Disk проверяются каждые 30 сек\n"
        "• При превышении порога отправляется алерт\n"
        "• Алерты не повторяются чаще чем раз в 5 мин\n\n"
        "<b>Команды:</b>\n"
        "/status - текущие метрики\n"
        "/services - статус сервисов\n"
        "/restart nginx - перезапуск сервиса\n"
        "/alerts 5 - последние 5 алертов\n"
        "/ping - проверка внешних хостов\n"
        "/speedtest - тест скорости интернета",
        parse_mode="HTML",
    )


@router.message(Command("status"))
async def cmd_status(message: Message) -> None:
    await message.answer("\U0001f504 Собираю данные...")

    cpu_info = CPUMonitor.get_detailed_info()
    mem_info = MemoryMonitor.get_detailed_info()
    disk_info = DiskMonitor.get_detailed_info()

    mem_total = MemoryMonitor.format_bytes(mem_info["total"])
    mem_used = MemoryMonitor.format_bytes(mem_info["used"])
    mem_available = MemoryMonitor.format_bytes(mem_info["available"])

    disk_total = MemoryMonitor.format_bytes(disk_info["total"])
    disk_used = MemoryMonitor.format_bytes(disk_info["used"])
    disk_free = MemoryMonitor.format_bytes(disk_info["free"])

    load_1, load_5, load_15 = cpu_info["load_avg"]

    text = (
        "\U0001f4bb <b>Состояние сервера</b>\n\n"
        f"<b>CPU:</b> {cpu_info['percent']:.1f}%\n"
        f"• Ядер: {cpu_info['count']} (логических: {cpu_info['count_logical']})\n"
        f"• Load avg: {load_1:.2f} / {load_5:.2f} / {load_15:.2f}\n\n"
        f"<b>RAM:</b> {mem_info['percent']:.1f}%\n"
        f"• Всего: {mem_total}\n"
        f"• Используется: {mem_used}\n"
        f"• Доступно: {mem_available}\n\n"
        f"<b>Disk (/):</b> {disk_info['percent']:.1f}%\n"
        f"• Всего: {disk_total}\n"
        f"• Занято: {disk_used}\n"
        f"• Свободно: {disk_free}"
    )

    if mem_info["swap_total"] > 0:
        swap_total = MemoryMonitor.format_bytes(mem_info["swap_total"])
        swap_used = MemoryMonitor.format_bytes(mem_info["swap_used"])
        text += (
            f"\n\n<b>Swap:</b> {mem_info['swap_percent']:.1f}%\n"
            f"• Всего: {swap_total}\n"
            f"• Используется: {swap_used}"
        )

    await message.answer(text, parse_mode="HTML")
