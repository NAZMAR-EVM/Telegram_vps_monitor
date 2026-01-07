from dataclasses import dataclass
from datetime import datetime


@dataclass
class Alert:
    id: int | None
    monitor_name: str
    value: float
    threshold: float
    message: str
    created_at: datetime

    @classmethod
    def from_row(cls, row: tuple) -> "Alert":
        return cls(
            id=row[0],
            monitor_name=row[1],
            value=row[2],
            threshold=row[3],
            message=row[4],
            created_at=datetime.fromisoformat(row[5]),
        )


@dataclass
class ServiceStatus:
    name: str
    active: bool
    status: str = ""

    @property
    def emoji(self) -> str:
        return "\u2705" if self.active else "\u274c"
