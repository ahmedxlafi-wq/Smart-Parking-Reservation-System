
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from pathlib import Path
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"

app = Flask(__name__, template_folder=str(TEMPLATES_DIR))
app.secret_key = "smart_parking_secret_key_change_later"

DATABASE = BASE_DIR / "database" / "parking.db"
SCHEMA = BASE_DIR / "database" / "schema.sql"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Initialize database
def init_db():
    conn = get_db_connection()

    with open(SCHEMA, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    conn.close()
    print("Database initialized successfully!")


# Admin permission check
def is_admin():
    return "user_id" in session and session.get("role") == "Admin"


# Home page
@app.route("/")
def home():
    return redirect(url_for("login"))


# Register
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]

        if not name or not email or not password:
            return "All fields are required!"

        conn = get_db_connection()

        try:
            existing_user = conn.execute(
                "SELECT * FROM Users WHERE Email = ?",
                (email,)
            ).fetchone()

            if existing_user:
                return "Email already registered!"

            password_hash = generate_password_hash(password)

            conn.execute(
                """
                INSERT INTO Users (Name, Email, Password_Hash, Role)
                VALUES (?, ?, ?, 'User')
                """,
                (name, email, password_hash)
            )

            conn.commit()

        finally:
            conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        conn = get_db_connection()

        try:
            user = conn.execute(
                "SELECT * FROM Users WHERE Email = ?",
                (email,)
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(
            user["Password_Hash"], password
        ):

            session.clear()
            session["user_id"] = user["User_ID"]
            session["name"] = user["Name"]
            session["role"] = user["Role"]

            return redirect(url_for("dashboard"))

        return "Invalid email or password!"

    return render_template("login.html")


# View and Search Parking Slots
@app.route("/slots")
def slots():

    if "user_id" not in session:
        return redirect(url_for("login"))

    start_time = request.args.get("start_time", "")
    end_time = request.args.get("end_time", "")
    error = None

    conn = get_db_connection()

    try:
        if start_time and end_time:

            if start_time >= end_time:
                error = "End time must be later than start time."
                parking_slots = []

            else:
                parking_slots = conn.execute(
                    """
                    SELECT *
                    FROM Parking_Slots AS p
                    WHERE p.Status = 'Available'
                    AND NOT EXISTS (
                        SELECT 1
                        FROM Reservations AS r
                        WHERE r.Slot_ID = p.Slot_ID
                        AND r.Reservation_Date = date('now', 'localtime')
                        AND r.Reservation_Status = 'Active'
                        AND r.Start_Time < ?
                        AND r.End_Time > ?
                    )
                    ORDER BY p.Slot_Number
                    """,
                    (end_time, start_time)
                ).fetchall()

        else:
            parking_slots = conn.execute(
                """
                SELECT *
                FROM Parking_Slots
                WHERE Status = 'Available'
                ORDER BY Slot_Number
                """
            ).fetchall()

    finally:
        conn.close()

    return render_template(
        "slots.html",
        parking_slots=parking_slots,
        start_time=start_time,
        end_time=end_time,
        error=error
    )


# Create Parking Reservation
@app.route("/book/<int:slot_id>", methods=["POST"])
def book_slot(slot_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    start_time = request.form.get("start_time", "")
    end_time = request.form.get("end_time", "")

    if not start_time or not end_time:
        return "Please enter start and end times!"

    try:
        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")
    except ValueError:
        return "Invalid time format!"

    if start >= end:
        return "End time must be later than start time!"

    current_time = datetime.now().strftime("%H:%M")

    if start_time <= current_time:
        return "Start time must be later than the current time!"

    conn = get_db_connection()

    try:
        slot = conn.execute(
            """
            SELECT * FROM Parking_Slots
            WHERE Slot_ID = ? AND Status = 'Available'
            """,
            (slot_id,)
        ).fetchone()

        if not slot:
            return "This parking slot is not available!"

        conn.execute(
            """
            INSERT INTO Reservations
            (
                User_ID,
                Slot_ID,
                Reservation_Date,
                Start_Time,
                End_Time,
                Reservation_Status
            )
            VALUES (?, ?, date('now', 'localtime'), ?, ?, 'Active')
            """,
            (
                session["user_id"],
                slot_id,
                start_time,
                end_time
            )
        )

        conn.commit()

        return """
            <h2>Reservation created successfully!</h2>
            <p>Your parking reservation has been saved.</p>
            <a href="/slots">Back to Parking Slots</a>
            <br>
            <a href="/dashboard">Dashboard</a>
        """

    except sqlite3.IntegrityError:
        conn.rollback()
        return "Unable to create reservation. The selected time may already be reserved!"

    finally:
        conn.close()


# View My Reservations
@app.route("/my-reservations")
def my_reservations():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        reservations = conn.execute(
            """
            SELECT
                r.Reservation_ID,
                r.Reservation_Date,
                r.Start_Time,
                r.End_Time,
                r.Reservation_Status,
                p.Slot_Number,
                p.Location
            FROM Reservations AS r
            JOIN Parking_Slots AS p
                ON r.Slot_ID = p.Slot_ID
            WHERE r.User_ID = ?
            ORDER BY r.Reservation_ID DESC
            """,
            (session["user_id"],)
        ).fetchall()

    finally:
        conn.close()

    return render_template(
        "my_reservations.html",
        reservations=reservations
    )


# Edit Reservation
@app.route("/edit-reservation/<int:reservation_id>", methods=["GET", "POST"])
def edit_reservation(reservation_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        reservation = conn.execute(
            """
            SELECT *
            FROM Reservations
            WHERE Reservation_ID = ?
            AND User_ID = ?
            """,
            (reservation_id, session["user_id"])
        ).fetchone()

        if not reservation:
            return "Reservation not found or access denied!"

        if reservation["Reservation_Status"] != "Active":
            return "Only active reservations can be edited!"

        if request.method == "POST":

            start_time = request.form.get("start_time", "")
            end_time = request.form.get("end_time", "")

            try:
                start = datetime.strptime(start_time, "%H:%M")
                end = datetime.strptime(end_time, "%H:%M")
            except ValueError:
                return "Invalid time format!"

            if start >= end:
                return "End time must be later than start time!"

            current_time = datetime.now().strftime("%H:%M")

            if start_time <= current_time:
                return "Start time must be later than the current time!"

            try:
                conn.execute(
                    """
                    UPDATE Reservations
                    SET Start_Time = ?, End_Time = ?
                    WHERE Reservation_ID = ?
                    AND User_ID = ?
                    AND Reservation_Status = 'Active'
                    """,
                    (
                        start_time,
                        end_time,
                        reservation_id,
                        session["user_id"]
                    )
                )

                conn.commit()

                return redirect(url_for("my_reservations"))

            except sqlite3.IntegrityError:
                conn.rollback()
                return "Unable to update reservation. The selected time may overlap with another reservation!"

        return render_template(
            "edit_reservation.html",
            reservation=reservation
        )

    finally:
        conn.close()


# Cancel Reservation
@app.route("/cancel-reservation/<int:reservation_id>", methods=["POST"])
def cancel_reservation(reservation_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        reservation = conn.execute(
            """
            SELECT *
            FROM Reservations
            WHERE Reservation_ID = ?
            AND User_ID = ?
            """,
            (reservation_id, session["user_id"])
        ).fetchone()

        if not reservation:
            return "Reservation not found or access denied!"

        if reservation["Reservation_Status"] != "Active":
            return "Only active reservations can be cancelled!"

        conn.execute(
            """
            UPDATE Reservations
            SET Reservation_Status = 'Cancelled'
            WHERE Reservation_ID = ?
            AND User_ID = ?
            """,
            (reservation_id, session["user_id"])
        )

        conn.commit()

        return redirect(url_for("my_reservations"))

    finally:
        conn.close()


# Admin Dashboard
@app.route("/admin")
def admin_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if not is_admin():
        return "Access Denied!"

    return f"""
        <h1>Welcome Admin {session['name']}!</h1>
        <p>Admin Dashboard</p>
        <a href="{url_for('admin_slots')}">Manage Parking Slots</a>
        <br>
        <a href="{url_for('logout')}">Logout</a>
    """


# View All Parking Slots (Admin)
@app.route("/admin/slots")
def admin_slots():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if not is_admin():
        return "Access Denied!"

    conn = get_db_connection()

    try:
        parking_slots = conn.execute(
            """
            SELECT *
            FROM Parking_Slots
            ORDER BY Slot_Number
            """
        ).fetchall()

    finally:
        conn.close()

    return render_template(
        "admin_slots.html",
        parking_slots=parking_slots
    )


# Add Parking Slot
@app.route("/admin/slots/add", methods=["POST"])
def add_parking_slot():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if not is_admin():
        return "Access Denied!"

    slot_number = request.form.get("slot_number", "").strip()
    location = request.form.get("location", "").strip()

    if not slot_number or not location:
        return "Slot number and location are required!"

    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO Parking_Slots (Slot_Number, Location, Status)
            VALUES (?, ?, 'Available')
            """,
            (slot_number, location)
        )

        conn.commit()

    except sqlite3.IntegrityError:
        conn.rollback()
        return "Unable to add parking slot. The slot number may already exist!"

    finally:
        conn.close()

    return redirect(url_for("admin_slots"))


# Edit Parking Slot
@app.route("/admin/slots/<int:slot_id>/edit", methods=["GET", "POST"])
def edit_parking_slot(slot_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    if not is_admin():
        return "Access Denied!"

    conn = get_db_connection()

    try:
        slot = conn.execute(
            """
            SELECT *
            FROM Parking_Slots
            WHERE Slot_ID = ?
            """,
            (slot_id,)
        ).fetchone()

        if not slot:
            return "Parking slot not found!"

        if request.method == "POST":

            slot_number = request.form.get("slot_number", "").strip()
            location = request.form.get("location", "").strip()

            if not slot_number or not location:
                return "Slot number and location are required!"

            try:
                conn.execute(
                    """
                    UPDATE Parking_Slots
                    SET Slot_Number = ?, Location = ?
                    WHERE Slot_ID = ?
                    """,
                    (slot_number, location, slot_id)
                )

                conn.commit()

                return redirect(url_for("admin_slots"))

            except sqlite3.IntegrityError:
                conn.rollback()
                return "Unable to update parking slot. The slot number may already exist!"

        return render_template(
            "edit_parking_slot.html",
            slot=slot
        )

    finally:
        conn.close()


# Change Parking Slot Status
@app.route("/admin/slots/<int:slot_id>/status", methods=["POST"])
def change_parking_slot_status(slot_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    if not is_admin():
        return "Access Denied!"

    new_status = request.form.get("status", "")

    if new_status not in ["Available", "Maintenance"]:
        return "Invalid parking slot status!"

    conn = get_db_connection()

    try:
        slot = conn.execute(
            """
            SELECT Slot_ID
            FROM Parking_Slots
            WHERE Slot_ID = ?
            """,
            (slot_id,)
        ).fetchone()

        if not slot:
            return "Parking slot not found!"

        conn.execute(
            """
            UPDATE Parking_Slots
            SET Status = ?
            WHERE Slot_ID = ?
            """,
            (new_status, slot_id)
        )

        conn.commit()

    finally:
        conn.close()

    return redirect(url_for("admin_slots"))


# Delete Parking Slot
@app.route("/admin/slots/<int:slot_id>/delete", methods=["POST"])
def delete_parking_slot(slot_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    if not is_admin():
        return "Access Denied!"

    conn = get_db_connection()

    try:
        slot = conn.execute(
            """
            SELECT Slot_ID
            FROM Parking_Slots
            WHERE Slot_ID = ?
            """,
            (slot_id,)
        ).fetchone()

        if not slot:
            return "Parking slot not found!"

        existing_reservations = conn.execute(
            """
            SELECT COUNT(*)
            FROM Reservations
            WHERE Slot_ID = ?
            """,
            (slot_id,)
        ).fetchone()[0]

        if existing_reservations > 0:
            return "Cannot delete this parking slot because it has reservation records!"

        conn.execute(
            """
            DELETE FROM Parking_Slots
            WHERE Slot_ID = ?
            """,
            (slot_id,)
        )

        conn.commit()

    finally:
        conn.close()

    return redirect(url_for("admin_slots"))


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
