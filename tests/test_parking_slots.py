
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent.parent / "database" / "parking.db"

def test_parking_slots_crud():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    try:
        # TEST 1: CREATE
        cursor.execute("""
            INSERT INTO Parking_Slots
            (Slot_Number, Location, Status)
            VALUES (?, ?, ?)
        """, ("TEST-P1", "Test Area", "Available"))

        slot_id = cursor.lastrowid
        print("TEST 1 PASSED: Parking slot created!")

        # TEST 2: READ
        cursor.execute("""
            SELECT * FROM Parking_Slots
            WHERE Slot_ID = ?
        """, (slot_id,))

        slot = cursor.fetchone()
        assert slot is not None
        assert slot[1] == "TEST-P1"
        print("TEST 2 PASSED: Parking slot retrieved!")

        # TEST 3: UPDATE
        cursor.execute("""
            UPDATE Parking_Slots
            SET Location = ?, Status = ?
            WHERE Slot_ID = ?
        """, ("Updated Area", "Maintenance", slot_id))

        cursor.execute("""
            SELECT Location, Status FROM Parking_Slots
            WHERE Slot_ID = ?
        """, (slot_id,))

        updated_slot = cursor.fetchone()
        assert updated_slot == ("Updated Area", "Maintenance")
        print("TEST 3 PASSED: Parking slot updated!")

        # TEST 4: DELETE
        cursor.execute("""
            DELETE FROM Parking_Slots
            WHERE Slot_ID = ?
        """, (slot_id,))

        cursor.execute("""
            SELECT * FROM Parking_Slots
            WHERE Slot_ID = ?
        """, (slot_id,))

        assert cursor.fetchone() is None
        print("TEST 4 PASSED: Parking slot deleted!")

        conn.rollback()
        print("Test data rolled back successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    test_parking_slots_crud()
