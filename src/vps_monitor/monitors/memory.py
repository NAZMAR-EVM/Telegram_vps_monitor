import psutil
from .base import BaseMonitor, MetricResult


class MemoryMonitor(BaseMonitor):
    @property
    def name(self) -> str:
        return "Memory"

    async def check(self) -> MetricResult:
        memory = psutil.virtual_memory()
        return self._create_result(memory.percent)

    @staticmethod
    def get_detailed_info() -> dict:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            "total": mem.total,
            "available": mem.available,
            "used": mem.used,
            "percent": mem.percent,
            "swap_total": swap.total,
            "swap_used": swap.used,
            "swap_percent": swap.percent,
        }

    @staticmethod
    def format_bytes(size: int) -> str:
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} PB"
