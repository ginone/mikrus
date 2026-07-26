"""SQLite helpers for McMarcin's orders."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "orders.db"

STATUSES = ("pending", "in_progress", "ready", "completed")
STATUS_LABELS = {
    "pending": "Oczekujące",
    "in_progress": "W trakcie",
    "ready": "Gotowe do odbioru",
    "completed": "Zakończone",
}
NEXT_STATUS = {
    "pending": "in_progress",
    "in_progress": "ready",
    "ready": "completed",
}


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the orders table if it does not exist."""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                item_id TEXT NOT NULL,
                item_name TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL
            )
            """
        )
        columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(orders)").fetchall()
        }
        if "notes" not in columns:
            conn.execute("ALTER TABLE orders ADD COLUMN notes TEXT NOT NULL DEFAULT ''")


def count_orders_by_item() -> dict[str, int]:
    """Return order counts per item_id (including completed)."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT item_id, COUNT(*) AS n FROM orders GROUP BY item_id"
        ).fetchall()
        return {str(row["item_id"]): int(row["n"]) for row in rows}


def create_order(
    customer_name: str,
    item_id: str,
    item_name: str,
    notes: str = "",
) -> int:
    """Insert an order and return its serial ID."""
    created_at = datetime.now(UTC).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO orders (
                customer_name, item_id, item_name, notes, status, created_at
            )
            VALUES (?, ?, ?, ?, 'pending', ?)
            """,
            (
                customer_name.strip(),
                item_id,
                item_name,
                notes.strip(),
                created_at,
            ),
        )
        order_id = cur.lastrowid
        if order_id is None:
            raise RuntimeError("Failed to create order: missing lastrowid")
        return order_id


def list_orders(*, include_completed: bool = False) -> list[sqlite3.Row]:
    """Return orders, optionally including completed ones."""
    with _connect() as conn:
        if include_completed:
            return conn.execute("SELECT * FROM orders ORDER BY id ASC").fetchall()
        return conn.execute(
            """
            SELECT * FROM orders
            WHERE status != 'completed'
            ORDER BY id ASC
            """
        ).fetchall()


def list_active_orders() -> list[sqlite3.Row]:
    """Return pending / in-progress / ready orders for the kitchen display."""
    with _connect() as conn:
        return conn.execute(
            """
            SELECT * FROM orders
            WHERE status IN ('pending', 'in_progress', 'ready')
            ORDER BY id ASC
            """
        ).fetchall()


def update_order_status(order_id: int, status: str) -> None:
    """Set an order's status."""
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")
    with _connect() as conn:
        conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            (status, order_id),
        )


def delete_order(order_id: int) -> None:
    """Hard-delete an order (cancel)."""
    with _connect() as conn:
        conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
