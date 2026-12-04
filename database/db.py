"""SQLite persistence layer for CyberGuard monitoring history."""

from datetime import datetime
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).parent / "cyberguard.db"


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection to cyberguard.db."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Create the system_snapshots table if it does not exist."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS system_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                cpu_percent REAL NOT NULL,
                ram_percent REAL NOT NULL,
                ram_used_gb REAL NOT NULL,
                ram_total_gb REAL NOT NULL,
                disk_percent REAL NOT NULL,
                os_info TEXT NOT NULL,
                encryption_status TEXT NOT NULL
            )
            """
        )
        conn.commit()


def log_snapshot(
    cpu_percent: float,
    ram_percent: float,
    ram_used_gb: float,
    ram_total_gb: float,
    disk_percent: float,
    os_info: str,
    encryption_status: str,
) -> None:
    """Insert a new hardware & security snapshot into SQLite."""
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO system_snapshots (
                created_at, cpu_percent, ram_percent, ram_used_gb,
                ram_total_gb, disk_percent, os_info, encryption_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                cpu_percent,
                ram_percent,
                ram_used_gb,
                ram_total_gb,
                disk_percent,
                os_info,
                encryption_status,
            ),
        )
        conn.commit()


def get_recent_snapshots(limit: int = 10) -> list[dict]:
    """Return the most recent monitoring snapshots."""
    init_db()
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM system_snapshots ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
