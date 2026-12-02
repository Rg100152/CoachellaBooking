import re

from utils.helpers import (
    generate_booking_ref,
    generate_transaction_id,
    iso,
    locked_until,
    utcnow,
)


def test_booking_ref_format_default():
    ref = generate_booking_ref()
    assert re.fullmatch(r"CHL-[A-Z0-9]{6}", ref), ref


def test_booking_ref_custom():
    ref = generate_booking_ref(prefix="X", length=4)
    assert re.fullmatch(r"X-[A-Z0-9]{4}", ref), ref


def test_booking_ref_unique():
    refs = {generate_booking_ref() for _ in range(200)}
    assert len(refs) > 150  # collisions vanishingly unlikely


def test_transaction_id_prefix():
    assert generate_transaction_id().startswith("DUMMY-")
    assert generate_transaction_id("RAZORPAY").startswith("RAZORPAY-")


def test_locked_until_is_future():
    assert locked_until(10) > iso(utcnow())


def test_iso_format():
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", iso(utcnow()))
