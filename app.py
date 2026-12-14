
# Step 6 – Complete Flask Backend
# Aadukalam Sports Arena - Full Stack Application
# Register Number: URK23CS1041

import os
import re
import sqlite3
from datetime import date
from functools import wraps

from flask import (
    Flask,
    jsonify,
    request,
    session,
    g,
    send_from_directory
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

APP_ENV = os.environ.get("APP_ENV", "development")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret")
DATABASE_PATH = os.environ.get("DATABASE_PATH", "arena.db")

if APP_ENV == "production":
    if not SECRET_KEY or SECRET_KEY == "dev-only-secret":
        raise RuntimeError("SECRET_KEY must be set in production")

app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = APP_ENV == "production"


# --------------------------------------------------
# 2. SEED ACCOUNT PASSWORDS
# --------------------------------------------------

SEED_PASSWORDS = {
    "nandhini@aadukalam.in": "Staff@2026",
    "arun@example.com": "Arun@2026",
    "divya@example.com": "Divya@2026",
    "farhan@example.com": "Farhan@2026"
}


# --------------------------------------------------
# 3. DATABASE CONNECTION
# --------------------------------------------------

def get_db():

    if "db" not in g:

        g.db = sqlite3.connect(DATABASE_PATH)

        g.db.row_factory = sqlite3.Row

        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


@app.teardown_appcontext
def close_db(exception=None):

    db = g.pop("db", None)

    if db is not None:
        db.close()


# --------------------------------------------------
# 4. DATABASE INITIALIZATION
# --------------------------------------------------

def init_db():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("PRAGMA foreign_keys = ON")

    try:

        with open("schema.sql", "r", encoding="utf-8") as file:
            connection.executescript(file.read())

        with open("seed.sql", "r", encoding="utf-8") as file:
            connection.executescript(file.read())

        for email, password in SEED_PASSWORDS.items():

            password_hash = generate_password_hash(password)

            connection.execute(
                """
                UPDATE users
                SET password_hash = ?
                WHERE email = ?
                """,
                (password_hash, email)
            )

        connection.commit()

    finally:
        connection.close()


if not os.path.exists(DATABASE_PATH):
    init_db()


# --------------------------------------------------
# 5. COMMON VALIDATION FUNCTIONS
# --------------------------------------------------

def valid_date(value):

    if not isinstance(value, str):
        return False

    try:
        date.fromisoformat(value)
        return True

    except ValueError:
        return False


def valid_email(value):

    if not isinstance(value, str):
        return False

    return bool(
        re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            value
        )
    )


def get_json_body():

    if not request.is_json:
        return None

    return request.get_json(silent=True)


def validation_error(details):

    return jsonify({
        "error": "Validation failed",
        "details": details
    }), 400


def get_pricing():

    # Uses the original pricing.py starter file.
    # Its six bugs will be fixed separately in Task 4.

    import pricing

    return pricing


# --------------------------------------------------
# 6. AUTHENTICATION DECORATORS
# --------------------------------------------------

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            return jsonify({
                "error": "Login required"
            }), 401

        return function(*args, **kwargs)

    return wrapper


def staff_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            return jsonify({
                "error": "Login required"
            }), 401

        user = get_db().execute(
            "SELECT role FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

        if user is None or user["role"] != "staff":

            return jsonify({
                "error": "Staff only"
            }), 403

        return function(*args, **kwargs)

    return wrapper


# --------------------------------------------------
# 7. HEALTH API
# --------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "ok",
        "env": APP_ENV
    }), 200


# --------------------------------------------------
# 8. HOME PAGE
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():

    return send_from_directory("static", "index.html")


# --------------------------------------------------
# 9. GET ALL ACTIVE COURTS
# --------------------------------------------------

@app.route("/api/courts", methods=["GET"])
def get_courts():

    db = get_db()

    sport = request.args.get("sport")

    if sport:

        courts = db.execute(
            """
            SELECT id, name, sport, price_per_hour
            FROM courts
            WHERE is_active = 1
            AND LOWER(sport) = LOWER(?)
            ORDER BY id
            """,
            (sport,)
        ).fetchall()

    else:

        courts = db.execute(
            """
            SELECT id, name, sport, price_per_hour
            FROM courts
            WHERE is_active = 1
            ORDER BY id
            """
        ).fetchall()

    return jsonify({
        "count": len(courts),
        "courts": [dict(row) for row in courts]
    }), 200


# --------------------------------------------------
# 10. GET SINGLE COURT
# --------------------------------------------------

@app.route("/api/courts/<int:court_id>", methods=["GET"])
def get_court(court_id):

    court = get_db().execute(
        """
        SELECT id, name, sport, price_per_hour
        FROM courts
        WHERE id = ? AND is_active = 1
        """,
        (court_id,)
    ).fetchone()

    if court is None:

        return jsonify({
            "error": "Court not found"
        }), 404

    return jsonify(dict(court)), 200


# --------------------------------------------------
# 11. COURT SLOT AVAILABILITY
# --------------------------------------------------

@app.route("/api/courts/<int:court_id>/slots", methods=["GET"])
def get_slots(court_id):

    db = get_db()

    court = db.execute(
        """
        SELECT id
        FROM courts
        WHERE id = ? AND is_active = 1
        """,
        (court_id,)
    ).fetchone()

    if court is None:

        return jsonify({
            "error": "Court not found"
        }), 404

    play_date = request.args.get("date")

    if not valid_date(play_date):

        return validation_error({
            "date": "A valid date in YYYY-MM-DD format is required"
        })

    bookings = db.execute(
        """
        SELECT start_hour, hours
        FROM bookings
        WHERE court_id = ?
        AND play_date = ?
        AND status = 'booked'
        """,
        (court_id, play_date)
    ).fetchall()

    unavailable = set()

    for booking in bookings:

        for hour in range(
            booking["start_hour"],
            booking["start_hour"] + booking["hours"]
        ):

            unavailable.add(hour)

    slots = []

    for hour in range(6, 22):

        slots.append({
            "hour": hour,
            "available": hour not in unavailable
        })

    return jsonify({
        "court_id": court_id,
        "date": play_date,
        "slots": slots
    }), 200


# --------------------------------------------------
# 12. REGISTER USER
# --------------------------------------------------

@app.route("/api/auth/register", methods=["POST"])
def register():

    data = get_json_body()

    if data is None:

        return jsonify({
            "error": "Request body must be JSON"
        }), 400

    if not isinstance(data, dict):

        return jsonify({
            "error": "Request body must be JSON"
        }), 400

    details = {}

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not isinstance(name, str) or not 2 <= len(name.strip()) <= 60:
        details["name"] = "Name must contain 2 to 60 characters"

    if not valid_email(email):
        details["email"] = "Enter a valid email address"

    if (
        not isinstance(password, str)
        or len(password) < 8
        or not re.search(r"[A-Za-z]", password)
        or not re.search(r"\d", password)
    ):
        details["password"] = "Password must have at least 8 characters, a letter and a digit"

    if details:
        return validation_error(details)

    email = email.strip().lower()
    name = name.strip()

    db = get_db()

    existing = db.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if existing:

        return jsonify({
            "error": "Email already registered"
        }), 409

    password_hash = generate_password_hash(password)

    cursor = db.execute(
        """
        INSERT INTO users (name, email, password_hash, role)
        VALUES (?, ?, ?, 'customer')
        """,
        (name, email, password_hash)
    )

    db.commit()

    user_id = cursor.lastrowid

    session.clear()
    session["user_id"] = user_id

    return jsonify({
        "user": {
            "id": user_id,
            "name": name,
            "email": email,
            "role": "customer"
        }
    }), 201


# --------------------------------------------------
# 13. LOGIN USER
# --------------------------------------------------

@app.route("/api/auth/login", methods=["POST"])
def login():

    data = get_json_body()

    if data is None or not isinstance(data, dict):

        return jsonify({
            "error": "Request body must be JSON"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):

        return validation_error({
            "email": "Email and password are required",
            "password": "Email and password are required"
        })

    email = email.strip().lower()

    user = get_db().execute(
        """
        SELECT id, name, email, password_hash, role
        FROM users
        WHERE email = ?
        """,
        (email,)
    ).fetchone()

    if (
        user is None
        or not check_password_hash(user["password_hash"], password)
    ):

        return jsonify({
            "error": "Invalid email or password"
        }), 401

    session.clear()
    session["user_id"] = user["id"]

    return jsonify({
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200


# --------------------------------------------------
# 14. LOGOUT USER
# --------------------------------------------------

@app.route("/api/auth/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "status": "logged out"
    }), 200


# --------------------------------------------------
# 15. GET LOGGED-IN USER
# --------------------------------------------------

@app.route("/api/auth/me", methods=["GET"])
@login_required
def current_user():

    user = get_db().execute(
        """
        SELECT id, name, email, role
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    if user is None:

        session.clear()

        return jsonify({
            "error": "Login required"
        }), 401

    return jsonify({
        "user": dict(user)
    }), 200


# --------------------------------------------------
# 16. GET PRICE QUOTE
# --------------------------------------------------

@app.route("/api/quote", methods=["GET", "POST"])
def get_quote():

    details = {}

    # Accept JSON from POST (current frontend) and query parameters from GET.
    if request.method == "POST":
        data = get_json_body()
        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be JSON"}), 400
        court_id = data.get("court_id")
        play_date = data.get("play_date", data.get("date"))
        start_hour = data.get("start_hour")
        hours = data.get("hours")
    else:
        court_id = request.args.get("court_id")
        play_date = request.args.get("play_date", request.args.get("date"))
        start_hour = request.args.get("start_hour")
        hours = request.args.get("hours")

    # Convert values safely; reject booleans and malformed values.
    try:
        if isinstance(court_id, bool):
            raise ValueError
        court_id = int(court_id)
        if court_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        details["court_id"] = "Must be a valid positive integer"

    if not valid_date(play_date):
        details["play_date"] = "Enter a valid date in YYYY-MM-DD format"

    try:
        if isinstance(start_hour, bool):
            raise ValueError
        start_hour = int(start_hour)
    except (TypeError, ValueError):
        details["start_hour"] = "Must be an integer"

    try:
        if isinstance(hours, bool):
            raise ValueError
        hours = int(hours)
    except (TypeError, ValueError):
        details["hours"] = "Must be an integer"

    if details:
        return validation_error(details)

    db = get_db()
    court = db.execute(
        """SELECT id, name, price_per_hour
           FROM courts
           WHERE id = ? AND is_active = 1""",
        (court_id,)
    ).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    pricing = get_pricing()
    slot_error = pricing.check_slot(start_hour, hours)
    if slot_error:
        return validation_error({"slot": slot_error})

    try:
        result = pricing.quote(
            court["price_per_hour"],
            play_date,
            start_hour,
            hours
        )
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({
        "court_id": court_id,
        "court_name": court["name"],
        "date": play_date,
        "play_date": play_date,
        "start_hour": start_hour,
        "hours": hours,
        "lines": result["lines"],
        "subtotal": result["subtotal"],
        "gst": result["gst"],
        "total": result["total"]
    }), 200


# --------------------------------------------------
# 17. CREATE BOOKING
# --------------------------------------------------

@app.route("/api/bookings", methods=["POST"])
@login_required
def create_booking():

    data = get_json_body()

    if data is None or not isinstance(data, dict):

        return jsonify({
            "error": "Request body must be JSON"
        }), 400

    details = {}

    court_id = data.get("court_id")
    play_date = data.get("play_date")
    start_hour = data.get("start_hour")
    hours = data.get("hours")

    def valid_integer(value):
        return isinstance(value, int) and not isinstance(value, bool)

    if not valid_integer(court_id) or court_id <= 0:
        details["court_id"] = "Must be a positive JSON integer"

    if not valid_date(play_date):
        details["date"] = "Enter a valid date in YYYY-MM-DD format"

    if not valid_integer(start_hour):
        details["start_hour"] = "Must be a JSON integer"

    if not valid_integer(hours):
        details["hours"] = "Must be a JSON integer"

    if details:
        return validation_error(details)

    db = get_db()

    court = db.execute(
        """
        SELECT id, name, price_per_hour
        FROM courts
        WHERE id = ? AND is_active = 1
        """,
        (court_id,)
    ).fetchone()

    if court is None:

        return jsonify({
            "error": "Court not found"
        }), 404

    pricing = get_pricing()

    slot_error = pricing.check_slot(start_hour, hours)

    if slot_error:

        return validation_error({
            "slot": slot_error
        })

    # Check every hour for an existing booking.
    existing = db.execute(
        """
        SELECT id
        FROM bookings
        WHERE court_id = ?
        AND play_date = ?
        AND status = 'booked'
        AND start_hour < ?
        AND (start_hour + hours) > ?
        """,
        (
            court_id,
            play_date,
            start_hour + hours,
            start_hour
        )
    ).fetchone()

    if existing:

        return jsonify({
            "error": "Slot already booked"
        }), 409

    # Calculate price on the server.
    # Never trust the amount sent by the browser.

    quote = pricing.quote(
        court["price_per_hour"],
        play_date,
        start_hour,
        hours
    )

    amount = quote["total"]

    cursor = db.execute(
        """
        INSERT INTO bookings
        (user_id, court_id, play_date, start_hour,
         hours, amount, status)
        VALUES (?, ?, ?, ?, ?, ?, 'booked')
        """,
        (
            session["user_id"],
            court_id,
            play_date,
            start_hour,
            hours,
            amount
        )
    )

    booking_id = cursor.lastrowid

    db.commit()

    booking = db.execute(
        """
        SELECT
            b.id,
            b.user_id,
            b.court_id,
            c.name AS court_name,
            b.play_date,
            b.start_hour,
            b.hours,
            b.amount,
            b.status
        FROM bookings b
        JOIN courts c ON b.court_id = c.id
        WHERE b.id = ?
        """,
        (booking_id,)
    ).fetchone()

    return jsonify(dict(booking)), 201


# --------------------------------------------------
# 18. GET MY BOOKINGS
# --------------------------------------------------

@app.route("/api/bookings/mine", methods=["GET"])
@login_required
def my_bookings():

    bookings = get_db().execute(
        """
        SELECT
            b.id,
            b.user_id,
            b.court_id,
            c.name AS court_name,
            b.play_date,
            b.start_hour,
            b.hours,
            b.amount,
            b.status
        FROM bookings b
        JOIN courts c ON b.court_id = c.id
        WHERE b.user_id = ?
        ORDER BY b.play_date, b.start_hour
        """,
        (session["user_id"],)
    ).fetchall()

    return jsonify({
        "count": len(bookings),
        "bookings": [dict(row) for row in bookings]
    }), 200


# --------------------------------------------------
# 19. CANCEL BOOKING
# --------------------------------------------------

@app.route("/api/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):

    db = get_db()

    booking = db.execute(
        """
        SELECT *
        FROM bookings
        WHERE id = ?
        """,
        (booking_id,)
    ).fetchone()

    if booking is None:

        return jsonify({
            "error": "Booking not found"
        }), 404

    user = db.execute(
        "SELECT role FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    is_staff = user is not None and user["role"] == "staff"

    if booking["user_id"] != session["user_id"] and not is_staff:

        return jsonify({
            "error": "Not your booking"
        }), 403

    if booking["status"] == "cancelled":

        return jsonify({
            "error": "Booking already cancelled"
        }), 409

    db.execute(
        """
        UPDATE bookings
        SET status = 'cancelled'
        WHERE id = ?
        """,
        (booking_id,)
    )

    db.commit()

    updated = db.execute(
        """
        SELECT
            b.id,
            b.user_id,
            b.court_id,
            c.name AS court_name,
            b.play_date,
            b.start_hour,
            b.hours,
            b.amount,
            b.status
        FROM bookings b
        JOIN courts c ON b.court_id = c.id
        WHERE b.id = ?
        """,
        (booking_id,)
    ).fetchone()

    return jsonify(dict(updated)), 200


# --------------------------------------------------
# 20. STAFF - GET BOOKINGS FOR A DATE
# --------------------------------------------------

@app.route("/api/admin/bookings", methods=["GET"])
@staff_required
def admin_bookings():

    play_date = request.args.get("date")

    if not valid_date(play_date):

        return validation_error({
            "date": "Enter a valid date in YYYY-MM-DD format"
        })

    bookings = get_db().execute(
        """
        SELECT
            b.id,
            b.user_id,
            b.court_id,
            c.name AS court_name,
            u.name AS customer_name,
            b.play_date,
            b.start_hour,
            b.hours,
            b.amount,
            b.status
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN courts c ON b.court_id = c.id
        WHERE b.play_date = ?
        ORDER BY b.court_id, b.start_hour
        """,
        (play_date,)
    ).fetchall()

    return jsonify({
        "count": len(bookings),
        "bookings": [dict(row) for row in bookings]
    }), 200


# --------------------------------------------------
# 21. JSON ERROR HANDLERS
# --------------------------------------------------

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "error": "Not found"
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({
        "error": "Method not allowed"
    }), 405


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({
        "error": "Internal server error"
    }), 500


# --------------------------------------------------
# 22. APPLICATION STARTUP
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
