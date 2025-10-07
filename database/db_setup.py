import sqlite3
import os
from datetime import datetime

def get_db_path():
    """Get the database file path"""
    return os.path.join(os.path.dirname(__file__), '..', 'airline_reservation.db')

def create_database():
    """Create the SQLite database and all tables"""
    db_path = get_db_path()
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                phone TEXT,
                is_admin BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create airlines table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS airlines (
                airline_id INTEGER PRIMARY KEY AUTOINCREMENT,
                airline_code TEXT UNIQUE NOT NULL,
                airline_name TEXT NOT NULL,
                country TEXT
            )
        ''')
        
        # Create flights table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS flights (
                flight_id INTEGER PRIMARY KEY AUTOINCREMENT,
                flight_number TEXT NOT NULL,
                airline_id INTEGER,
                departure_city TEXT NOT NULL,
                arrival_city TEXT NOT NULL,
                departure_date DATE NOT NULL,
                departure_time TIME NOT NULL,
                arrival_date DATE NOT NULL,
                arrival_time TIME NOT NULL,
                total_seats INTEGER NOT NULL,
                available_seats INTEGER NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                status TEXT DEFAULT 'ACTIVE',
                FOREIGN KEY (airline_id) REFERENCES airlines (airline_id)
            )
        ''')
        
        # Create bookings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                flight_id INTEGER,
                passenger_name TEXT NOT NULL,
                passenger_email TEXT NOT NULL,
                passenger_phone TEXT,
                seat_number TEXT,
                booking_status TEXT DEFAULT 'CONFIRMED',
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (flight_id) REFERENCES flights (flight_id)
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_flights_route ON flights(departure_city, arrival_city)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_flights_date ON flights(departure_date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_bookings_flight ON bookings(flight_id)')
        
        conn.commit()
        print("Database and tables created successfully!")
        
    except sqlite3.Error as e:
        print(f"Error creating database: {e}")
        return False
    finally:
        if conn:
            conn.close()
    
    return True

def get_db_connection():
    """Get a database connection with row factory"""
    try:
        db_path = get_db_path()
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn
    except sqlite3.Error as e:
        print(f"Database connection error: {e}")
        return None

def initialize_database():
    """Initialize the database with tables and sample data"""
    if create_database():
        print("Database initialization completed successfully!")
        return True
    else:
        print("Database initialization failed!")
        return False

if __name__ == "__main__":
    initialize_database()