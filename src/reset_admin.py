
import sqlite3
from pathlib import Path
from getpass import getpass
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE = BASE_DIR / "database" / "parking.db"

email = input("Enter your registered email: ").strip()
password = getpass("Enter your new password: ")
confirm = getpass("Confirm your new password: ")

if not email or not password:
    print("Email and password are required!")
    raise SystemExit

if password != confirm:
    print("Passwords do not match!")
    raise SystemExit

if len(password) < 8:
    print("Password must be at least 8 characters!")
    raise SystemExit

conn = sqlite3.connect(DATABASE)

user = conn.execute(
    "SELECT User_ID FROM Users WHERE Email = ?",
    (email,)
).fetchone()

if user:
    password_hash = generate_password_hash(password)

    conn.execute(
        """
        UPDATE Users
        SET Password_Hash = ?, Role = 'Admin'
        WHERE Email = ?
        """,
        (password_hash, email)
    )

    conn.commit()
    print("Password updated and account is now Admin!")
else:
    print("Email not found! No changes were made.")

conn.close()
