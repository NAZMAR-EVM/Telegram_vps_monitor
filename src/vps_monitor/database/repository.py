from datetime import datetime
from .db import get_connection
from .models import Alert


class AlertRepository:
    @staticmethod
    async def create(alert: Alert) -> int:
        conn = await get_connection()
        cursor = await conn.execute(
            """
            INSERT INTO alerts (monitor_name, value, threshold, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                alert.monitor_name,
                alert.value,
                alert.threshold,
                alert.message,
                alert.created_at.isoformat(),
            ),
        )
        await conn.commit()
        return cursor.lastrowid or 0

    @staticmethod
    async def get_recent(limit: int = 10) -> list[Alert]:
        conn = await get_connection()
        cursor = await conn.execute(
            """
            SELECT id, monitor_name, value, threshold, message, created_at
            FROM alerts
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = await cursor.fetchall()
        return [Alert.from_row(row) for row in rows]

    @staticmethod
    async def get_last_by_monitor(monitor_name: str) -> Alert | None:
        conn = await get_connection()
        cursor = await conn.execute(
            """
            SELECT id, monitor_name, value, threshold, message, created_at
            FROM alerts
            WHERE monitor_name = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (monitor_name,),
        )
        row = await cursor.fetchone()
        return Alert.from_row(row) if row else None

    @staticmethod
    async def cleanup_old(days: int = 30) -> int:
        conn = await get_connection()
        cursor = await conn.execute(
            """
            DELETE FROM alerts
            WHERE created_at < datetime('now', ?)
            """,
            (f"-{days} days",),
        )
        await conn.commit()
        return cursor.rowcount
