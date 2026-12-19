
import sqlite3
from pathlib import Path
from uuid import uuid4

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE = BASE_DIR / "database" / "parking.db"
SCHEMA = BASE_DIR / "database" / "schema.sql"


@pytest.fixture
def db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.execute("PRAGMA foreign_keys = ON")

    with open(SCHEMA, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    try:
        conn.execute("BEGIN")
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def reservation_data(db_connection):
    unique = uuid4().hex[:8]

    user_id = db_connection.execute("""
        INSERT INTO Users (Name, Email, Password_Hash, Role)
        VALUES (?, ?, ?, 'User')
    """, ("Test User", f"test_{unique}@example.com", "test_hash")).lastrowid

    slot1 = db_connection.execute("""
        INSERT INTO Parking_Slots (Slot_Number, Location)
        VALUES (?, ?)
    """, (f"T1-{unique}", "Test Area")).lastrowid

    slot2 = db_connection.execute("""
        INSERT INTO Parking_Slots (Slot_Number, Location)
        VALUES (?, ?)
    """, (f"T2-{unique}", "Test Area")).lastrowid

    test_date = db_connection.execute(
        "SELECT date('now', '+30 days')"
    ).fetchone()[0]

    reservation1 = db_connection.execute("""
        INSERT INTO Reservations
        (User_ID, Slot_ID, Reservation_Date, Start_Time, End_Time)
        VALUES (?, ?, ?, '10:00', '11:00')
    """, (user_id, slot1, test_date)).lastrowid

    reservation2 = db_connection.execute("""
        INSERT INTO Reservations
        (User_ID, Slot_ID, Reservation_Date, Start_Time, End_Time)
        VALUES (?, ?, ?, '12:00', '13:00')
    """, (user_id, slot2, test_date)).lastrowid

    return user_id, slot1, slot2, test_date, reservation1, reservation2


def test_prevent_overlapping_insert(db_connection, reservation_data):
    user_id, slot1, _, test_date, _, _ = reservation_data

    with pytest.raises(sqlite3.IntegrityError):
        db_connection.execute("""
            INSERT INTO Reservations
            (User_ID, Slot_ID, Reservation_Date, Start_Time, End_Time)
            VALUES (?, ?, ?, '10:30', '11:30')
        """, (user_id, slot1, test_date))


def test_prevent_overlapping_update(db_connection, reservation_data):
    _, slot1, _, _, _, reservation2 = reservation_data

    with pytest.raises(sqlite3.IntegrityError):
        db_connection.execute("""
            UPDATE Reservations
            SET Slot_ID = ?, Start_Time = '10:30', End_Time = '11:30'
            WHERE Reservation_ID = ?
        """, (slot1, reservation2))
