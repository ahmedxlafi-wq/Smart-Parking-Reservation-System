
import sqlite3
from pathlib import Path
from uuid import uuid4

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "database" / "parking.db"
SCHEMA = BASE_DIR / "database" / "schema.sql"

conn = sqlite3.connect(DATABASE)
conn.execute("PRAGMA foreign_keys = ON")

# Make sure the latest triggers exist
with open(SCHEMA, "r", encoding="utf-8") as file:
    conn.executescript(file.read())

try:
    conn.execute("BEGIN")

    unique = uuid4().hex[:8]

    # Create temporary test user
    cursor = conn.execute("""
        INSERT INTO Users (Name, Email, Password_Hash, Role)
        VALUES (?, ?, ?, 'User')
    """, ("Test User", f"test_{unique}@example.com", "test_hash"))

    user_id = cursor.lastrowid

    # Create two temporary parking slots
    slot1 = conn.execute("""
        INSERT INTO Parking_Slots (Slot_Number, Location)
        VALUES (?, ?)
    """, (f"T1-{unique}", "Test Area")).lastrowid

    slot2 = conn.execute("""
        INSERT INTO Parking_Slots (Slot_Number, Location)
        VALUES (?, ?)
    """, (f"T2-{unique}", "Test Area")).lastrowid

    test_date = conn.execute(
        "SELECT date('now', '+30 days')"
    ).fetchone()[0]

    # First reservation: 10:00 - 11:00
    reservation1 = conn.execute("""
        INSERT INTO Reservations
        (User_ID, Slot_ID, Reservation_Date, Start_Time, End_Time)
        VALUES (?, ?, ?, '10:00', '11:00')
    """, (user_id, slot1, test_date)).lastrowid

    # TEST 1: Insert overlapping reservation
    try:
        conn.execute("""
            INSERT INTO Reservations
            (User_ID, Slot_ID, Reservation_Date, Start_Time, End_Time)
            VALUES (?, ?, ?, '10:30', '11:30')
        """, (user_id, slot1, test_date))

        print("TEST 1 FAILED: Overlapping booking was allowed!")

    except sqlite3.IntegrityError:
        print("TEST 1 PASSED: Overlapping booking prevented!")

    # Second reservation on another slot
    reservation2 = conn.execute("""
        INSERT INTO Reservations
        (User_ID, Slot_ID, Reservation_Date, Start_Time, End_Time)
        VALUES (?, ?, ?, '12:00', '13:00')
    """, (user_id, slot2, test_date)).lastrowid

    # TEST 2: Update reservation to an overlapping time
    try:
        conn.execute("""
            UPDATE Reservations
            SET Slot_ID = ?, Start_Time = '10:30', End_Time = '11:30'
            WHERE Reservation_ID = ?
        """, (slot1, reservation2))

        print("TEST 2 FAILED: Overlapping update was allowed!")

    except sqlite3.IntegrityError:
        print("TEST 2 PASSED: Overlapping update prevented!")

finally:
    # Remove all temporary test data
    conn.rollback()
    conn.close()

print("Test completed. Database test data rolled back.")
