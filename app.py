"""CoachellaBooking — Flask backend (Step 3 minimal, hybrid 'c').

Architecture (user choice 'c'):
  plain HTML + CSS + JS frontend  (www/, served by Flask; Capacitor can bundle)
  + Flask + SQLite backend        (JSON API; ACID seat-lock in Step 4)
  + Capacitor shell               (instead of hand-written Kotlin; scaffold, see capacitor/)

NOTE: Step 4 booking/payment (`seat_allocator`, `booking_engine`, `payment_handler`,
`ticket_generator`) is still PENDING. No `/api/book`, no QR, no admin yet.
OnionCaps project is separate and untouched.
"""

import os

from flask import Flask, jsonify, send_from_directory

from config import DATABASE, SECRET_KEY
from core import db_manager
from core.event_manager import (
    available,
    get_event,
    list_events,
    list_ticket_types,
)

WWW_DIR = "www"

app = Flask(__name__, static_folder=None)
app.config["SECRET_KEY"] = SECRET_KEY
app.config["DATABASE"] = DATABASE


# ---- Frontend (plain HTML/CSS/JS) -----------------------------------------

@app.route("/")
def index():
    return send_from_directory(WWW_DIR, "index.html")


@app.route("/<path:filename>")
def www_static(filename):
    return send_from_directory(WWW_DIR, filename)


# ---- JSON API -------------------------------------------------------------

@app.route("/api/events")
def api_events():
    return jsonify(list_events())


@app.route("/api/events/<int:event_id>")
def api_event(event_id):
    event = get_event(event_id)
    if not event:
        return jsonify({"error": "event not found"}), 404
    ticket_types = list_ticket_types(event_id)
    for tt in ticket_types:
        tt["available"] = available(tt)
    return jsonify({"event": event, "ticket_types": ticket_types})


@app.route("/api/health")
def api_health():
    return jsonify({"ok": True, "gateway": "dummy", "step4": "pending"})


if __name__ == "__main__":
    db_manager.init_db()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=True,
    )
