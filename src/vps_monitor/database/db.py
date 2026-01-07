import aiosqlite
from pathlib import Path

_connection: aiosqlite.Connection | None = None


async def init_db(db_path: str) -> aiosqlite.Connection:
    global _connection

    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    _connection = await aiosqlite.connect(db_path)
    await _connection.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            monitor_name TEXT NOT NULL,
            value REAL NOT NULL,
            threshold REAL NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    await _connection.commit()
    return _connection


async def get_connection() -> aiosqlite.Connection:
    if _connection is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    return _connection


async def close_db() -> None:
    global _connection
    if _connection:
        await _connection.close()
        _connection = None
