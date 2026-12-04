from datetime import datetime, timezone

from src.config.database import get_connection

ALLOWED_STATUSES = {"new", "in_progress", "pending_user", "resolved", "closed"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ticket(ticket_id: str | int, user_id: str, role: str) -> dict | None:
    try:
        ticket_id = int(ticket_id)
    except (TypeError, ValueError) as error:
        raise ValueError("Ticket ID must be a number.") from error

    query = "SELECT * FROM tickets WHERE id = ?"
    values: list[object] = [ticket_id]
    if role == "user":
        query += " AND user_id = ?"
        values.append(user_id)

    with get_connection() as connection:
        row = connection.execute(query, values).fetchone()
    return dict(row) if row else None


def create_ticket(user_id: str, subject: str, description: str) -> dict:
    subject = subject.strip()
    description = description.strip()
    if not subject or not description:
        raise ValueError("Ticket subject and description are required.")

    now = _now()
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO tickets (user_id, subject, description, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, subject, description, "new", now, now),
        )
        ticket_id = cursor.lastrowid

    return _ticket(ticket_id, user_id, "admin")


def update_ticket_status(ticket_id: str, status: str, user_id: str, role: str) -> dict:
    status = status.strip().lower()
    if status not in ALLOWED_STATUSES:
        allowed = ", ".join(sorted(ALLOWED_STATUSES))
        raise ValueError(f"Status must be one of: {allowed}.")

    ticket = _ticket(ticket_id, user_id, role)
    if ticket is None:
        raise ValueError("Ticket was not found or you do not have access to it.")

    with get_connection() as connection:
        connection.execute(
            "UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?",
            (status, _now(), ticket["id"]),
        )
    return _ticket(ticket["id"], user_id, role)


def delete_ticket(ticket_id: str, user_id: str, role: str) -> dict:
    ticket = _ticket(ticket_id, user_id, role)
    if ticket is None:
        raise ValueError("Ticket was not found or you do not have access to it.")

    with get_connection() as connection:
        connection.execute("DELETE FROM tickets WHERE id = ?", (ticket["id"],))
    return {"id": ticket["id"], "deleted": True}


def list_tickets() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM tickets ORDER BY created_at DESC LIMIT 100").fetchall()
    return [dict(row) for row in rows]
