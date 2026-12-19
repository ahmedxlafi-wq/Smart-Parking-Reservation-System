
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE = BASE_DIR / "database" / "parking.db"

email = input("Enter your registered email: ").strip()

conn = sqlite3.connect(DATABASE)

user = conn.execute(
    "SELECT User_ID, Name, Role FROM Users WHERE Email = ?",
    (email,)
).fetchone()

if user:
    conn.execute(
        "UPDATE Users SET Role = 'Admin' WHERE Email = ?",
        (email,)
    )
    conn.commit()
    print("Account successfully updated to Admin!")
else:
    print("Email not found!")

conn.close()
