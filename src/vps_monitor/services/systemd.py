import asyncio
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class RestartResult:
    success: bool
    message: str


class SystemdManager:
    def __init__(self, allowed_services: list[str]):
        self.allowed_services = set(allowed_services)

    def is_allowed(self, service: str) -> bool:
        return service in self.allowed_services

    async def restart_service(self, name: str) -> RestartResult:
        if not self.is_allowed(name):
            return RestartResult(
                success=False,
                message=f"Сервис '{name}' не в списке разрешённых",
            )

        try:
            proc = await asyncio.create_subprocess_exec(
                "systemctl", "restart", name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await proc.communicate()

            if proc.returncode == 0:
                logger.info(f"Service {name} restarted successfully")
                return RestartResult(
                    success=True,
                    message=f"Сервис '{name}' успешно перезапущен",
                )
            else:
                error = stderr.decode().strip()
                logger.error(f"Failed to restart {name}: {error}")
                return RestartResult(
                    success=False,
                    message=f"Ошибка перезапуска '{name}': {error}",
                )
        except Exception as e:
            logger.error(f"Exception restarting {name}: {e}")
            return RestartResult(success=False, message=f"Исключение: {e}")

    async def stop_service(self, name: str) -> RestartResult:
        if not self.is_allowed(name):
            return RestartResult(
                success=False,
                message=f"Сервис '{name}' не в списке разрешённых",
            )

        try:
            proc = await asyncio.create_subprocess_exec(
                "systemctl", "stop", name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await proc.communicate()

            if proc.returncode == 0:
                return RestartResult(success=True, message=f"Сервис '{name}' остановлен")
            else:
                return RestartResult(success=False, message=stderr.decode().strip())
        except Exception as e:
            return RestartResult(success=False, message=str(e))

    async def start_service(self, name: str) -> RestartResult:
        if not self.is_allowed(name):
            return RestartResult(
                success=False,
                message=f"Сервис '{name}' не в списке разрешённых",
            )

        try:
            proc = await asyncio.create_subprocess_exec(
                "systemctl", "start", name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await proc.communicate()

            if proc.returncode == 0:
                return RestartResult(success=True, message=f"Сервис '{name}' запущен")
            else:
                return RestartResult(success=False, message=stderr.decode().strip())
        except Exception as e:
            return RestartResult(success=False, message=str(e))
