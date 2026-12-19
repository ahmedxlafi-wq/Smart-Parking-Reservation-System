
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE = Path(__file__).resolve().parent.parent / "database" / "parking.db"

def test_users_crud():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    try:
        # TEST 1: CREATE
        password = "Test123456"
        password_hash = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO Users (Name, Email, Password_Hash, Role)
            VALUES (?, ?, ?, ?)
        """, ("Test User", "test_user_crud@example.com",
              password_hash, "User"))

        user_id = cursor.lastrowid
        print("TEST 1 PASSED: User created!")

        # TEST 2: READ
        cursor.execute("""
            SELECT Name, Email, Password_Hash, Role
            FROM Users WHERE User_ID = ?
        """, (user_id,))

        user = cursor.fetchone()

        assert user is not None
        assert user[0] == "Test User"
        assert user[1] == "test_user_crud@example.com"
        assert check_password_hash(user[2], password)
        assert user[3] == "User"

        print("TEST 2 PASSED: User retrieved!")

        # TEST 3: UPDATE
        cursor.execute("""
            UPDATE Users
            SET Name = ?
            WHERE User_ID = ?
        """, ("Updated Test User", user_id))

        cursor.execute("""
            SELECT Name FROM Users WHERE User_ID = ?
        """, (user_id,))

        assert cursor.fetchone()[0] == "Updated Test User"
        print("TEST 3 PASSED: User updated!")

        # TEST 4: DELETE
        cursor.execute("""
            DELETE FROM Users WHERE User_ID = ?
        """, (user_id,))

        cursor.execute("""
            SELECT * FROM Users WHERE User_ID = ?
        """, (user_id,))

        assert cursor.fetchone() is None
        print("TEST 4 PASSED: User deleted!")

        conn.rollback()
        print("Test data rolled back successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    test_users_crud()
