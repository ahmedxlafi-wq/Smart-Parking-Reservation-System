# Smart Parking Reservation System

## Project Overview
The Smart Parking Reservation System is a web-based application that allows users to view available parking slots, create reservations, manage their bookings, and allows administrators to manage parking slots.

**Course:** Software Engineering (901341)
**Section:** S1

## Technologies Used
- Python
- Flask
- SQLite
- HTML
- Pytest
- Werkzeug Password Hashing

## Main Features

- **FR-1 – User Registration and Login:** Users can register and log in securely. The system supports User and Admin roles.
- **FR-2 – View Parking Slots:** Users can view parking slots and their availability.
- **FR-3 – Create Reservations:** Users can reserve available parking slots. The system prevents overlapping reservations.
- **FR-4 – Manage Reservations:** Users can view, edit, and cancel their reservations.
- **FR-5 – Admin Management:** Administrators can add, edit, update the status of, and delete parking slots when no reservation records are associated with them.

## Non-Functional Requirements

- **NFR-1 – Usability:** The system shall provide a simple and user-friendly interface.
- **NFR-2 – Performance:** The system shall respond to user requests within a reasonable time.
- **NFR-3 – Security:** The system shall protect user accounts and prevent unauthorized access.
- **NFR-4 – Reliability:** The system shall maintain accurate reservation data and prevent conflicting reservations for the same parking slot and time period.

## Database Design
The system uses SQLite and includes three main tables:

1. Users
2. Parking_Slots
3. Reservations

The database schema is available in `database/schema.sql`.

## Project Structure

- `src/` – Application source code and admin scripts.
- `templates/` – HTML pages.
- `database/` – Database schema.
- `tests/` – Automated tests.
- `requirements.txt` – Required Python packages.

## Installation and Setup

1. Clone or download the repository.
2. Open the project folder in a terminal.
3. Install the required packages:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
python src/app.py
```

5. Open the application in your browser at:

```text
http://127.0.0.1:5000
```

The database is initialized automatically when the application starts.

## Creating an Admin Account

1. Register a normal user through the application.
2. Stop the running application.
3. Run:

```bash
python src/create_admin.py
```

4. Enter the registered user's email address.
5. Restart the application and log in using that account.

## Running Tests

Run the automated tests using:

```bash
python -m pytest tests/ -v
```

**Latest test result:** 5 tests passed.

The tests cover:
- User CRUD operations.
- Parking slot CRUD operations.
- Reservation CRUD operations.
- Prevention of overlapping reservations during insertion and updating.

## Short User Guide

### User
1. Register a new account or log in.
2. View available parking slots.
3. Select a slot and create a reservation.
4. Open My Reservations to view, edit, or cancel bookings.

### Admin
1. Log in using an administrator account.
2. Open the Admin Dashboard.
3. Add new parking slots or edit existing ones.
4. Change parking slot status.
5. Delete parking slots only when they have no reservation records.

## GitHub Repository

https://github.com/ahmedxlafi-wq/Smart-Parking-Reservation-System