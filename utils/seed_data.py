import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.db_manager import close_db, get_db, init_db, transaction  # noqa: E402

# Sample festival. Prices in paise (100 paise = 1 INR). Dates ISO YYYY-MM-DD.
SAMPLE_EVENT = {
    "name": "Coachella 2027",
    "venue": "Empire Polo Club, Indio, CA",
    "start_date": "2027-04-09",
    "end_date": "2027-04-18",
    "description": (
        "Two weekends of music, art, and festival magic. "
        "Demo seed event for the CoachellaBooking system."
    ),
    "banner_image": None,
}

# name, price (paise), total_quantity, max_per_user
SAMPLE_TICKET_TYPES = [
    ("General (GA)", 149000, 1000, 4),
    ("GA+", 249000, 500, 4),
    ("VIP", 399000, 100, 2),
]


def seed():
    init_db()
    conn = get_db()
    try:
        count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        if count > 0:
            print("Events already seeded (%d). Skipping." % count)
            return

        with transaction(conn):
            cur = conn.execute(
                """INSERT INTO events
                       (name, venue, start_date, end_date, description, banner_image)
                   VALUES (?,?,?,?,?,?)""",
                (
                    SAMPLE_EVENT["name"],
                    SAMPLE_EVENT["venue"],
                    SAMPLE_EVENT["start_date"],
                    SAMPLE_EVENT["end_date"],
                    SAMPLE_EVENT["description"],
                    SAMPLE_EVENT["banner_image"],
                ),
            )
            event_id = cur.lastrowid
            for name, price, total, max_per_user in SAMPLE_TICKET_TYPES:
                conn.execute(
                    """INSERT INTO ticket_types
                           (event_id, name, price, total_quantity, sold_quantity, max_per_user)
                       VALUES (?,?,?,?,0,?)""",
                    (event_id, name, price, total, max_per_user),
                )
        print(
            "Seeded event '%s' + %d ticket types."
            % (SAMPLE_EVENT["name"], len(SAMPLE_TICKET_TYPES))
        )
    finally:
        close_db(conn)


if __name__ == "__main__":
    seed()
