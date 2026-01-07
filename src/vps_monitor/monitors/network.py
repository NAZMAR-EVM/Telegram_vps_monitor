import asyncio
from dataclasses import dataclass
import psutil


@dataclass
class PingResult:
    host: str
    reachable: bool
    latency_ms: float | None

    @property
    def emoji(self) -> str:
        return "\u2705" if self.reachable else "\u274c"

    def format(self) -> str:
        if self.reachable and self.latency_ms is not None:
            return f"{self.emoji} {self.host}: {self.latency_ms:.1f}ms"
        return f"{self.emoji} {self.host}: недоступен"


@dataclass
class NetworkCheckResult:
    ping_results: list[PingResult]
    failed_count: int

    @property
    def is_alert(self) -> bool:
        return self.failed_count > 0

    @property
    def message(self) -> str:
        if not self.is_alert:
            return ""
        failed = [r.host for r in self.ping_results if not r.reachable]
        return f"Хосты недоступны: {', '.join(failed)}"


class NetworkMonitor:
    def __init__(self, hosts: list[str]):
        self.hosts = hosts

    @property
    def name(self) -> str:
        return "Network"

    async def check(self) -> NetworkCheckResult:
        results = await asyncio.gather(*[self._ping(host) for host in self.hosts])
        failed_count = sum(1 for r in results if not r.reachable)
        return NetworkCheckResult(ping_results=list(results), failed_count=failed_count)

    async def _ping(self, host: str) -> PingResult:
        try:
            proc = await asyncio.create_subprocess_exec(
                "ping", "-c", "1", "-W", "3", host,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await proc.communicate()

            if proc.returncode == 0:
                output = stdout.decode()
                latency = self._parse_latency(output)
                return PingResult(host=host, reachable=True, latency_ms=latency)
            return PingResult(host=host, reachable=False, latency_ms=None)
        except Exception:
            return PingResult(host=host, reachable=False, latency_ms=None)

    @staticmethod
    def _parse_latency(output: str) -> float | None:
        try:
            for line in output.split("\n"):
                if "time=" in line:
                    time_part = line.split("time=")[1]
                    return float(time_part.split()[0])
        except (IndexError, ValueError):
            pass
        return None

    @staticmethod
    def get_interfaces_info() -> list[dict]:
        interfaces = []
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()

        for iface, stat in stats.items():
            info = {
                "name": iface,
                "is_up": stat.isup,
                "speed": stat.speed,
                "addresses": [],
            }
            if iface in addrs:
                for addr in addrs[iface]:
                    if addr.family.name in ("AF_INET", "AF_INET6"):
                        info["addresses"].append({
                            "family": addr.family.name,
                            "address": addr.address,
                        })
            interfaces.append(info)
        return interfaces
