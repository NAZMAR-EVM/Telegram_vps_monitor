import asyncio
import logging
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor

import speedtest

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=1)


@dataclass
class SpeedTestResult:
    download_mbps: float
    upload_mbps: float
    ping_ms: float
    server_name: str
    server_country: str
    success: bool
    error: str = ""

    def format(self) -> str:
        if not self.success:
            return f"❌ Ошибка: {self.error}"

        return (
            f"📥 Download: <b>{self.download_mbps:.1f} Mbps</b>\n"
            f"📤 Upload: <b>{self.upload_mbps:.1f} Mbps</b>\n"
            f"🏓 Ping: <b>{self.ping_ms:.1f} ms</b>\n"
            f"🌍 Сервер: {self.server_name}, {self.server_country}"
        )


class SpeedTestMonitor:
    @staticmethod
    def _run_speedtest() -> SpeedTestResult:
        try:
            st = speedtest.Speedtest()
            st.get_best_server()

            download = st.download() / 1_000_000
            upload = st.upload() / 1_000_000
            ping = st.results.ping

            server = st.results.server
            server_name = server.get("sponsor", "Unknown")
            server_country = server.get("country", "Unknown")

            return SpeedTestResult(
                download_mbps=download,
                upload_mbps=upload,
                ping_ms=ping,
                server_name=server_name,
                server_country=server_country,
                success=True,
            )
        except Exception as e:
            logger.error(f"Speedtest error: {e}")
            return SpeedTestResult(
                download_mbps=0,
                upload_mbps=0,
                ping_ms=0,
                server_name="",
                server_country="",
                success=False,
                error=str(e),
            )

    @classmethod
    async def run(cls) -> SpeedTestResult:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(_executor, cls._run_speedtest)
