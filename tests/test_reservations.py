
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent.parent / "database" / "parking.db"

def test_reservations_crud():
    conn = sqlite3.connect(DATABASE)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    try:
        # Create temporary user
        cursor.execute("""
            INSERT INTO Users (Name, Email, Password_Hash, Role)
            VALUES (?, ?, ?, ?)
        """, ("Test User", "reservation_test@example.com",
              "test_hash", "User"))
        user_id = cursor.lastrowid

        # Create temporary parking slot
        cursor.execute("""
            INSERT INTO Parking_Slots (Slot_Number, Location, Status)
            VALUES (?, ?, ?)
        """, ("TEST-R1", "Test Area", "Available"))
        slot_id = cursor.lastrowid

        # TEST 1: CREATE
        cursor.execute("""
            INSERT INTO Reservations
            (User_ID, Slot_ID, Reservation_Date,
             Start_Time, End_Time, Reservation_Status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, slot_id, "2026-12-20",
              "09:00", "10:00", "Active"))

        reservation_id = cursor.lastrowid
        print("TEST 1 PASSED: Reservation created!")

        # TEST 2: READ
        cursor.execute("""
            SELECT * FROM Reservations
            WHERE Reservation_ID = ?
        """, (reservation_id,))

        reservation = cursor.fetchone()

        assert reservation is not None
        assert reservation[1] == user_id
        assert reservation[2] == slot_id
        print("TEST 2 PASSED: Reservation retrieved!")

        # TEST 3: UPDATE
        cursor.execute("""
            UPDATE Reservations
            SET Start_Time = ?, End_Time = ?
            WHERE Reservation_ID = ?
        """, ("10:00", "11:00", reservation_id))

        cursor.execute("""
            SELECT Start_Time, End_Time
            FROM Reservations
            WHERE Reservation_ID = ?
        """, (reservation_id,))

        updated = cursor.fetchone()

        assert updated == ("10:00", "11:00")
        print("TEST 3 PASSED: Reservation updated!")

        # TEST 4: CANCEL (Soft Delete)
        cursor.execute("""
            UPDATE Reservations
            SET Reservation_Status = 'Cancelled'
            WHERE Reservation_ID = ?
        """, (reservation_id,))

        cursor.execute("""
            SELECT Reservation_Status
            FROM Reservations
            WHERE Reservation_ID = ?
        """, (reservation_id,))

        status = cursor.fetchone()

        assert status[0] == "Cancelled"
        print("TEST 4 PASSED: Reservation cancelled!")

        # Verify reservation still exists
        cursor.execute("""
            SELECT COUNT(*) FROM Reservations
            WHERE Reservation_ID = ?
        """, (reservation_id,))

        assert cursor.fetchone()[0] == 1
        print("TEST 5 PASSED: Cancelled reservation preserved!")

        conn.rollback()
        print("Test data rolled back successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    test_reservations_crud()
