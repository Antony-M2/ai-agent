"""SQLite-backed IT ticket store (created on first use)."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agentkit import env

DB = Path(env("HELPDESK_DB") or Path(__file__).resolve().parents[2] / ".data" / "tickets.db")
CATEGORIES = ("network", "hardware", "software", "access", "email", "other")
PRIORITIES = ("low", "medium", "high", "critical")
STATUSES = ("open", "in_progress", "waiting_on_user", "resolved", "closed")


def _db() -> sqlite3.Connection:
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL,
            category TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open',
            requester TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS notes (
            ticket_id INTEGER NOT NULL REFERENCES tickets(id), note TEXT NOT NULL, created_at TEXT NOT NULL);
    """)
    return con


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def create_ticket(title: str, description: str, category: str = "other", priority: str = "medium",
                  requester: str = "current-user") -> dict[str, Any]:
    """Open a new IT support ticket.

    Args:
        title: Short summary, e.g. "VPN disconnects every 10 minutes".
        description: Details: symptoms, device/OS, what was tried.
        category: One of network, hardware, software, access, email, other.
        priority: One of low, medium, high, critical (critical = many users or business stopped).
        requester: Username of the person reporting the issue.
    """
    category = category if category in CATEGORIES else "other"
    priority = priority if priority in PRIORITIES else "medium"
    with _db() as con:
        cur = con.execute("INSERT INTO tickets (title, description, category, priority, requester, created_at, "
                          "updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                          (title, description, category, priority, requester, _now(), _now()))
    return get_ticket(cur.lastrowid)


def get_ticket(ticket_id: int) -> dict[str, Any]:
    """Get a ticket with its notes.

    Args:
        ticket_id: Ticket number.
    """
    with _db() as con:
        row = con.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if not row:
            return {"error": f"Ticket {ticket_id} not found"}
        notes = [dict(n) for n in con.execute("SELECT note, created_at FROM notes WHERE ticket_id = ?", (ticket_id,))]
    return {**dict(row), "notes": notes}


def search_tickets(query: str = "", status: str = "", requester: str = "") -> list[dict[str, Any]]:
    """Search tickets by text, status and/or requester (most recent first, max 20).

    Args:
        query: Text to look for in title or description (empty = any).
        status: Filter by status: open, in_progress, waiting_on_user, resolved, closed (empty = any).
        requester: Filter by requester username (empty = any).
    """
    sql, args = "SELECT id, title, category, priority, status, requester, updated_at FROM tickets WHERE 1=1", []
    if query:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        args += [f"%{query}%"] * 2
    if status:
        sql += " AND status = ?"
        args.append(status)
    if requester:
        sql += " AND requester = ?"
        args.append(requester)
    with _db() as con:
        return [dict(r) for r in con.execute(sql + " ORDER BY id DESC LIMIT 20", args)]


def update_ticket(ticket_id: int, status: str = "", note: str = "", priority: str = "") -> dict[str, Any]:
    """Update a ticket's status / priority and/or add a note.

    Args:
        ticket_id: Ticket number.
        status: New status (open, in_progress, waiting_on_user, resolved, closed) or empty to keep.
        note: Note to append (troubleshooting steps, links), or empty.
        priority: New priority (low, medium, high, critical) or empty to keep.
    """
    if status and status not in STATUSES:
        return {"error": f"status must be one of {STATUSES}"}
    if priority and priority not in PRIORITIES:
        return {"error": f"priority must be one of {PRIORITIES}"}
    with _db() as con:
        if not con.execute("SELECT 1 FROM tickets WHERE id = ?", (ticket_id,)).fetchone():
            return {"error": f"Ticket {ticket_id} not found"}
        if status:
            con.execute("UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?", (status, _now(), ticket_id))
        if priority:
            con.execute("UPDATE tickets SET priority = ?, updated_at = ? WHERE id = ?", (priority, _now(), ticket_id))
        if note:
            con.execute("INSERT INTO notes VALUES (?, ?, ?)", (ticket_id, note, _now()))
    return get_ticket(ticket_id)
