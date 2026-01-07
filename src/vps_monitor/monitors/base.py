from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class MetricResult:
    name: str
    value: float
    threshold: float
    is_alert: bool
    message: str

    @property
    def status_emoji(self) -> str:
        return "\u26a0\ufe0f" if self.is_alert else "\u2705"

    def format_status(self) -> str:
        return f"{self.status_emoji} {self.name}: {self.value:.1f}% (порог: {self.threshold}%)"


class BaseMonitor(ABC):
    def __init__(self, threshold: float):
        self.threshold = threshold

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def check(self) -> MetricResult:
        pass

    def _create_result(self, value: float, message: str = "") -> MetricResult:
        is_alert = value >= self.threshold
        if not message:
            message = f"{self.name} превысил порог: {value:.1f}% >= {self.threshold}%"
        return MetricResult(
            name=self.name,
            value=value,
            threshold=self.threshold,
            is_alert=is_alert,
            message=message if is_alert else "",
        )
