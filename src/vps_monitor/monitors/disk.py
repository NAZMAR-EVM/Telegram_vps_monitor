import psutil
from .base import BaseMonitor, MetricResult


class DiskMonitor(BaseMonitor):
    def __init__(self, threshold: float, path: str = "/"):
        super().__init__(threshold)
        self.path = path

    @property
    def name(self) -> str:
        return "Disk"

    async def check(self) -> MetricResult:
        disk = psutil.disk_usage(self.path)
        return self._create_result(disk.percent)

    @staticmethod
    def get_detailed_info(path: str = "/") -> dict:
        disk = psutil.disk_usage(path)
        return {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent,
        }

    @staticmethod
    def get_all_partitions() -> list[dict]:
        partitions = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                partitions.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "total": usage.total,
                    "used": usage.used,
                    "free": usage.free,
                    "percent": usage.percent,
                })
            except PermissionError:
                continue
        return partitions
