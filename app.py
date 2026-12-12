
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

aapp = Flask(__name__, template_folder="templates")
app.secret_key = "smart_parking_secret_key_change_later"

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "database" / "parking.db"
SCHEMA = BASE_DIR / "database" / "schema.sql"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Initialize database
def init_db():
    conn = get_db_connection()

    with open(SCHEMA, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    conn.close()
    print("Database initialized successfully!")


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

        existing_user = conn.execute(
            "SELECT * FROM Users WHERE Email = ?",
            (email,)
        ).fetchone()

        if existing_user:
            conn.close()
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

        user = conn.execute(
            "SELECT * FROM Users WHERE Email = ?",
            (email,)
        ).fetchone()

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


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] == "Admin":
        return redirect(url_for("admin_dashboard"))

    return f"""
        <h1>Welcome {session['name']}!</h1>
        <p>User Dashboard</p>
        <a href="/logout">Logout</a>
    """


# Admin Dashboard
@app.route("/admin")
def admin_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "Admin":
        return "Access Denied!"

    return f"""
        <h1>Welcome Admin {session['name']}!</h1>
        <p>Admin Dashboard</p>
        <a href="/logout">Logout</a>
    """


# Logout
@app.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
