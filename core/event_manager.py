"""Event + ticket-type reads (Step 3 minimal). Flask-free; raw SQL on SQLite."""

from core.db_manager import get_db, close_db, query_db


def list_events():
    conn = get_db()
    try:
        return [dict(r) for r in query_db(
            conn, "SELECT * FROM events ORDER BY start_date ASC"
        )]
    finally:
        close_db(conn)


def get_event(event_id):
    conn = get_db()
    try:
        row = query_db(conn, "SELECT * FROM events WHERE id = ?", (event_id,), one=True)
        return dict(row) if row else None
    finally:
        close_db(conn)


def list_ticket_types(event_id):
    conn = get_db()
    try:
        return [dict(r) for r in query_db(
            conn,
            """SELECT * FROM ticket_types WHERE event_id = ?
               ORDER BY price ASC""",
            (event_id,),
        )]
    finally:
        close_db(conn)


def available(ticket_type_row):
    return max(0, ticket_type_row["total_quantity"] - ticket_type_row["sold_quantity"])
