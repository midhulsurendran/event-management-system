-- schema.sql

-- 1. Users Table
-- Stores login info. 'security_answer' is used for password recovery.
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL, -- This stores 'admin' for the admin account
    password TEXT NOT NULL,
    security_answer TEXT,       -- Stores the answer to "What is your favorite color?"
    role TEXT DEFAULT 'user'    -- 'user' or 'admin'
);

-- 2. Bookings Table
-- Stores event details, pricing, and cancellation status.
-- schema.sql (Updated Bookings Table)
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    event_type TEXT,
    package_type TEXT,
    services TEXT,
    venue TEXT,
    guest_count INTEGER,
    date TEXT,
    total_price REAL,
    emi_months INTEGER,
    status TEXT DEFAULT 'Pending',
    cancellation_reason TEXT,
    specifications TEXT,  -- NEW COLUMN: Stores user custom notes
    FOREIGN KEY(user_id) REFERENCES users(id)
);

-- 3. Feedback Table
-- Stores feedback submitted after booking.
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    message TEXT,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

-- schema.sql (Add this to the bottom)

CREATE TABLE IF NOT EXISTS packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,          -- e.g. "Wedding"
    price REAL,                  -- e.g. 50000
    description TEXT,            -- Short summary
    features TEXT,               -- Detailed list (Food, Decor, etc.)
    image_url TEXT               -- URL for a dummy image
);