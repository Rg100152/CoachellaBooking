import sqlite3
from contextlib import contextmanager

from config import DATABASE

# Full schema. Kept PostgreSQL-ready (standard SQL); no ORM lock-in.
SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    venue TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    description TEXT,
    banner_image TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ticket_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    price INTEGER NOT NULL,                 -- paise (100 paise = 1 INR)
    total_quantity INTEGER NOT NULL,
    sold_quantity INTEGER NOT NULL DEFAULT 0,
    max_per_user INTEGER NOT NULL DEFAULT 4,
    UNIQUE(event_id, name)
);

CREATE TABLE IF NOT EXISTS seats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_type_id INTEGER NOT NULL REFERENCES ticket_types(id) ON DELETE CASCADE,
    seat_number TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'AVAILABLE',  -- AVAILABLE | LOCKED | SOLD
    locked_until TIMESTAMP,
    locked_by TEXT,
    UNIQUE(ticket_type_id, seat_number)
);
CREATE INDEX IF NOT EXISTS idx_seats_status ON seats(status);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_ref TEXT NOT NULL UNIQUE,       -- CHL-XXXXXX
    user_email TEXT NOT NULL,
    user_name TEXT NOT NULL,
    user_phone TEXT,
    event_id INTEGER NOT NULL REFERENCES events(id),
    total_amount INTEGER NOT NULL,          -- paise
    status TEXT NOT NULL DEFAULT 'PENDING', -- PENDING | CONFIRMED | CANCELLED
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_bookings_ref ON bookings(booking_ref);

CREATE TABLE IF NOT EXISTS booking_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    ticket_type_id INTEGER NOT NULL REFERENCES ticket_types(id),
    seat_id INTEGER REFERENCES seats(id),
    qty INTEGER NOT NULL,
    price_at_booking INTEGER NOT NULL       -- snapshot, paise
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    gateway TEXT NOT NULL,                  -- dummy | razorpay
    transaction_id TEXT,
    amount INTEGER NOT NULL,                -- paise
    status TEXT NOT NULL DEFAULT 'INITIATED', -- INITIATED | SUCCESS | FAILED
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


def get_db():
    """Open a SQLite connection: Row factory, FK enforced, autocommit mode.

    We manage transactions explicitly (see `transaction`), so
    isolation_level=None (autocommit). WAL enabled by init_db.
    """
    conn = sqlite3.connect(DATABASE, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def close_db(conn):
    if conn is not None:
        conn.close()


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    close_db(conn)
    # WAL for concurrency; harmless if unsupported.
    try:
        c = get_db()
        c.execute("PRAGMA journal_mode=WAL")
        close_db(c)
    except Exception:
        pass


@contextmanager
def transaction(conn):
    """ACID block. BEGIN IMMEDIATE takes the write lock up front so two
    concurrent callers can't both pass the availability check (race-safe).

    Usage:
        with transaction(conn):
            ...
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()


def query_db(conn, query, args=(), one=False):
    cur = conn.execute(query, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows
