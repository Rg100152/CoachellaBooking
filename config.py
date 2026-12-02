import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Flask
SECRET_KEY = os.environ.get("COACHELLA_SECRET", "dev-only-change-me")

# Database (SQLite file; keep PostgreSQL-ready, no ORM lock-in)
DATABASE = os.environ.get(
    "COACHELLA_DB", os.path.join(BASE_DIR, "coachella.db")
)

# Admin (simple token + session, same spirit as OnionCaps)
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "default-admin-token")

# Seat locking (Phase 2 seat map; harmless for quantity-only Phase 1)
LOCK_MINUTES = int(os.environ.get("LOCK_MINUTES", "10"))

# Booking reference: CHL-XXXXXX (6 alphanumeric from `secrets`)
BOOKING_REF_PREFIX = os.environ.get("BOOKING_REF_PREFIX", "CHL")
BOOKING_REF_LENGTH = int(os.environ.get("BOOKING_REF_LENGTH", "6"))

# Money: prices stored in paise (100 paise = 1 INR)
CURRENCY = os.environ.get("CURRENCY", "INR")

# Payment gateway: 'dummy' now; 'razorpay' later (# TODO in payment_handler)
PAYMENT_GATEWAY = os.environ.get("PAYMENT_GATEWAY", "dummy")
