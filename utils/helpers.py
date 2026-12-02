from __future__ import annotations

import secrets
import string
from datetime import datetime, timedelta, timezone

from config import BOOKING_REF_PREFIX, BOOKING_REF_LENGTH, LOCK_MINUTES

# ---- Time -----------------------------------------------------------------

def utcnow() -> datetime:
    """Timezone-aware current UTC time."""
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    """Format datetime as UTC 'YYYY-MM-DD HH:MM:SS' (lexicographically sortable)."""
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def locked_until(minutes: int | None = None) -> str:
    """ISO timestamp `minutes` from now (default LOCK_MINUTES) for seat holds."""
    mins = LOCK_MINUTES if minutes is None else minutes
    return iso(utcnow() + timedelta(minutes=mins))


# ---- Identifiers ----------------------------------------------------------

_ALPHABET = string.ascii_uppercase + string.digits


def generate_booking_ref(prefix: str | None = None, length: int | None = None) -> str:
    """Booking reference like 'CHL-XXXXXX' (cryptographically random body)."""
    pre = BOOKING_REF_PREFIX if prefix is None else prefix
    n = BOOKING_REF_LENGTH if length is None else length
    body = "".join(secrets.choice(_ALPHABET) for _ in range(n))
    return f"{pre}-{body}"


def generate_transaction_id(prefix: str = "DUMMY") -> str:
    """Dummy/transaction id for the payments table."""
    return f"{prefix}-{secrets.token_hex(8)}"
