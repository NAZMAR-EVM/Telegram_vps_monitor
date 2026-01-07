import asyncio
from dataclasses import dataclass
from ..database.models import ServiceStatus


@dataclass
class SystemdCheckResult:
    services: list[ServiceStatus]
    failed_count: int

    @property
    def is_alert(self) -> bool:
        return self.failed_count > 0

    @property
    def message(self) -> str:
        if not self.is_alert:
            return ""
        failed = [s.name for s in self.services if not s.active]
        return f"Сервисы не работают: {', '.join(failed)}"


class SystemdMonitor:
    def __init__(self, services: list[str]):
        self.services = services

    @property
    def name(self) -> str:
        return "Systemd"

    async def check(self) -> SystemdCheckResult:
        statuses = await asyncio.gather(
            *[self._get_service_status(s) for s in self.services]
        )
        failed_count = sum(1 for s in statuses if not s.active)
        return SystemdCheckResult(services=list(statuses), failed_count=failed_count)

    async def _get_service_status(self, name: str) -> ServiceStatus:
        try:
            proc = await asyncio.create_subprocess_exec(
                "systemctl", "is-active", name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()
            status = stdout.decode().strip()
            return ServiceStatus(name=name, active=(status == "active"), status=status)
        except Exception as e:
            return ServiceStatus(name=name, active=False, status=f"error: {e}")

    @staticmethod
    async def get_service_details(name: str) -> str:
        try:
            proc = await asyncio.create_subprocess_exec(
                "systemctl", "status", name, "--no-pager",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await proc.communicate()
            return stdout.decode() or stderr.decode()
        except Exception as e:
            return f"Error getting status: {e}"
