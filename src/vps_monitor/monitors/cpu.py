import psutil
from .base import BaseMonitor, MetricResult


class CPUMonitor(BaseMonitor):
    @property
    def name(self) -> str:
        return "CPU"

    async def check(self) -> MetricResult:
        cpu_percent = psutil.cpu_percent(interval=1)
        return self._create_result(cpu_percent)

    @staticmethod
    def get_detailed_info() -> dict:
        return {
            "percent": psutil.cpu_percent(interval=1),
            "count": psutil.cpu_count(),
            "count_logical": psutil.cpu_count(logical=True),
            "freq": psutil.cpu_freq(),
            "load_avg": psutil.getloadavg(),
        }
