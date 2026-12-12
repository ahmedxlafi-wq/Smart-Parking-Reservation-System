
PRAGMA foreign_keys = ON;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS Users (
    User_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT NOT NULL,
    Email TEXT NOT NULL UNIQUE,
    Password_Hash TEXT NOT NULL,
    Role TEXT NOT NULL DEFAULT 'User'
        CHECK (Role IN ('User', 'Admin'))
);

-- 2. Parking Slots Table
CREATE TABLE IF NOT EXISTS Parking_Slots (
    Slot_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Slot_Number TEXT NOT NULL UNIQUE,
    Location TEXT NOT NULL,
    Status TEXT NOT NULL DEFAULT 'Available'
        CHECK (Status IN ('Available', 'Maintenance'))
);

-- 3. Reservations Table
CREATE TABLE IF NOT EXISTS Reservations (
    Reservation_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    User_ID INTEGER NOT NULL,
    Slot_ID INTEGER NOT NULL,

    Reservation_Date TEXT NOT NULL DEFAULT (date('now')),
    Start_Time TEXT NOT NULL,
    End_Time TEXT NOT NULL,

    Reservation_Status TEXT NOT NULL DEFAULT 'Active'
        CHECK (Reservation_Status IN
        ('Active', 'Cancelled', 'Completed')),

    FOREIGN KEY (User_ID) REFERENCES Users(User_ID),
    FOREIGN KEY (Slot_ID) REFERENCES Parking_Slots(Slot_ID),

    CHECK (
        Start_Time GLOB '[0-2][0-9]:[0-5][0-9]'
        AND substr(Start_Time, 1, 2) BETWEEN '00' AND '23'
    ),

    CHECK (
        End_Time GLOB '[0-2][0-9]:[0-5][0-9]'
        AND substr(End_Time, 1, 2) BETWEEN '00' AND '23'
    ),

    CHECK (End_Time > Start_Time)
);



-- 6. Prevent overlapping reservations
CREATE TRIGGER IF NOT EXISTS Prevent_Overlapping_Reservations
BEFORE INSERT ON Reservations
WHEN NEW.Reservation_Status = 'Active'
BEGIN
    SELECT CASE
        WHEN EXISTS (
            SELECT 1
            FROM Reservations
            WHERE Slot_ID = NEW.Slot_ID
              AND Reservation_Date = NEW.Reservation_Date
              AND Reservation_Status = 'Active'
              AND NEW.Start_Time < End_Time
              AND NEW.End_Time > Start_Time
        )
        THEN RAISE(ABORT, 'This slot is already reserved')
    END;
END;
-- Prevent overlapping reservations when updating
CREATE TRIGGER IF NOT EXISTS Prevent_Overlapping_Reservations_Update
BEFORE UPDATE ON Reservations
WHEN NEW.Reservation_Status = 'Active'
BEGIN
    SELECT CASE
        WHEN EXISTS (
            SELECT 1
            FROM Reservations
            WHERE Slot_ID = NEW.Slot_ID
              AND Reservation_Date = NEW.Reservation_Date
              AND Reservation_Status = 'Active'
              AND Reservation_ID <> NEW.Reservation_ID
              AND NEW.Start_Time < End_Time
              AND NEW.End_Time > Start_Time
        )
        THEN RAISE(ABORT, 'This slot is already reserved')
    END;
END;

-- 7. Indexes for faster searching
CREATE INDEX IF NOT EXISTS idx_reservation_slot
ON Reservations(Slot_ID);

CREATE INDEX IF NOT EXISTS idx_reservation_user
ON Reservations(User_ID);
