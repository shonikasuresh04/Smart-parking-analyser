
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "smart-parking-secret-key"

DATABASE = "parking.db"
TOTAL_SLOTS = 12


# Connect to database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database and parking slots
def initialize_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_name TEXT UNIQUE,
            status TEXT DEFAULT 'Available'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            owner_name TEXT,
            slot_id INTEGER,
            entry_time TEXT,
            exit_time TEXT,
            FOREIGN KEY(slot_id) REFERENCES slots(id)
        )
    """)

    for number in range(1, TOTAL_SLOTS + 1):
        conn.execute(
            "INSERT OR IGNORE INTO slots (slot_name) VALUES (?)",
            ("P" + str(number),)
        )

    conn.commit()
    conn.close()


# Dashboard
@app.route("/")
def home():
    conn = get_db()

    total = conn.execute(
        "SELECT COUNT(*) FROM slots"
    ).fetchone()[0]

    occupied = conn.execute(
        "SELECT COUNT(*) FROM slots WHERE status='Occupied'"
    ).fetchone()[0]

    available = total - occupied

    slots = conn.execute(
        "SELECT * FROM slots ORDER BY id"
    ).fetchall()

    vehicles = conn.execute("""
        SELECT vehicles.*, slots.slot_name
        FROM vehicles
        JOIN slots ON vehicles.slot_id = slots.id
        WHERE vehicles.exit_time IS NULL
        ORDER BY vehicles.id DESC
    """).fetchall()

    history = conn.execute("""
        SELECT vehicles.*, slots.slot_name
        FROM vehicles
        JOIN slots ON vehicles.slot_id = slots.id
        ORDER BY vehicles.id DESC
        LIMIT 10
    """).fetchall()

    # Hourly vehicle entry statistics
    hourly = conn.execute("""
        SELECT substr(entry_time, 12, 2) AS hour,
               COUNT(*) AS total
        FROM vehicles
        GROUP BY hour
        ORDER BY hour
    """).fetchall()

    hours = [row["hour"] for row in hourly]
    counts = [row["total"] for row in hourly]

    conn.close()

    return render_template(
        "index.html",
        total=total,
        occupied=occupied,
        available=available,
        slots=slots,
        vehicles=vehicles,
        history=history,
        hours=hours,
        counts=counts
    )


# Vehicle entry
@app.route("/entry", methods=["POST"])
def entry():
    vehicle_number = request.form.get(
        "vehicle_number", ""
    ).strip().upper()

    owner_name = request.form.get(
        "owner_name", ""
    ).strip()

    slot_id = request.form.get("slot_id", type=int)

    if not vehicle_number or not slot_id:
        flash("Please enter vehicle details and select a slot.", "error")
        return redirect(url_for("home"))

    conn = get_db()

    slot = conn.execute(
        "SELECT * FROM slots WHERE id=? AND status='Available'",
        (slot_id,)
    ).fetchone()

    existing = conn.execute("""
        SELECT id FROM vehicles
        WHERE vehicle_number=? AND exit_time IS NULL
    """, (vehicle_number,)).fetchone()

    if not slot:
        flash("This parking slot is not available.", "error")

    elif existing:
        flash("This vehicle is already parked.", "error")

    else:
        entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn.execute("""
            INSERT INTO vehicles
            (vehicle_number, owner_name, slot_id, entry_time)
            VALUES (?, ?, ?, ?)
        """, (vehicle_number, owner_name, slot_id, entry_time))

        conn.execute(
            "UPDATE slots SET status='Occupied' WHERE id=?",
            (slot_id,)
        )

        conn.commit()
        flash("Vehicle parked successfully!", "success")

    conn.close()
    return redirect(url_for("home"))


# Vehicle exit
@app.route("/exit/<int:vehicle_id>", methods=["POST"])
def exit_vehicle(vehicle_id):
    conn = get_db()

    vehicle = conn.execute("""
        SELECT * FROM vehicles
        WHERE id=? AND exit_time IS NULL
    """, (vehicle_id,)).fetchone()

    if vehicle:
        exit_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn.execute(
            "UPDATE vehicles SET exit_time=? WHERE id=?",
            (exit_time, vehicle_id)
        )

        conn.execute(
            "UPDATE slots SET status='Available' WHERE id=?",
            (vehicle["slot_id"],)
        )

        conn.commit()
        flash("Vehicle exit recorded successfully!", "success")
    else:
        flash("Vehicle record not found.", "error")

    conn.close()
    return redirect(url_for("home"))


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
