import asyncio
import logging
from ..monitors.base import BaseMonitor
from ..monitors.systemd import SystemdMonitor
from ..monitors.network import NetworkMonitor
from .alerter import Alerter

logger = logging.getLogger(__name__)


class MonitorScheduler:
    def __init__(
        self,
        monitors: list[BaseMonitor],
        systemd_monitor: SystemdMonitor | None,
        network_monitor: NetworkMonitor | None,
        alerter: Alerter,
        interval: int,
    ):
        self.monitors = monitors
        self.systemd_monitor = systemd_monitor
        self.network_monitor = network_monitor
        self.alerter = alerter
        self.interval = interval
        self._task: asyncio.Task | None = None
        self._running = False

    async def _run_loop(self) -> None:
        self._running = True
        logger.info(f"Monitor scheduler started (interval: {self.interval}s)")

        while self._running:
            try:
                await self._check_all()
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")

            await asyncio.sleep(self.interval)

    async def _check_all(self) -> None:
        for monitor in self.monitors:
            try:
                result = await monitor.check()
                if result.is_alert:
                    await self.alerter.send_alert(result)
            except Exception as e:
                logger.error(f"Error checking {monitor.name}: {e}")

        if self.systemd_monitor:
            try:
                result = await self.systemd_monitor.check()
                if result.is_alert:
                    await self.alerter.send_service_alert(result.message)
            except Exception as e:
                logger.error(f"Error checking systemd: {e}")

        if self.network_monitor:
            try:
                result = await self.network_monitor.check()
                if result.is_alert:
                    await self.alerter.send_network_alert(result.message)
            except Exception as e:
                logger.error(f"Error checking network: {e}")

    def start(self) -> None:
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._run_loop())
            logger.info("Scheduler task created")

    def stop(self) -> None:
        self._running = False
        if self._task and not self._task.done():
            self._task.cancel()
            logger.info("Scheduler stopped")
