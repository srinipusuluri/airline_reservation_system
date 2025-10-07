import sqlite3
import bcrypt
from datetime import datetime, date
from database.db_setup import get_db_connection

# User Operations
def create_user(username, email, password, first_name, last_name, phone=None, is_admin=False):
    """Create a new user with hashed password"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        
        # Hash the password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, first_name, last_name, phone, is_admin)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (username, email, password_hash, first_name, last_name, phone, is_admin))
        
        conn.commit()
        user_id = cursor.lastrowid
        return user_id
        
    except sqlite3.IntegrityError as e:
        print(f"User creation error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None
    finally:
        conn.close()

def authenticate_user(username, password):
    """Authenticate user with username and password"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash']):
            return dict(user)
        return None
        
    except Exception as e:
        print(f"Authentication error: {e}")
        return None
    finally:
        conn.close()

def get_user_by_id(user_id):
    """Get user information by user ID"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None
        
    except Exception as e:
        print(f"Error fetching user: {e}")
        return None
    finally:
        conn.close()

def update_user_profile(user_id, **kwargs):
    """Update user profile information"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Build dynamic update query
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ['first_name', 'last_name', 'email', 'phone']:
                fields.append(f"{key} = ?")
                values.append(value)
        
        if not fields:
            return False
        
        values.append(user_id)
        query = f"UPDATE users SET {', '.join(fields)} WHERE user_id = ?"
        
        cursor.execute(query, values)
        conn.commit()
        return cursor.rowcount > 0
        
    except Exception as e:
        print(f"Error updating user profile: {e}")
        return False
    finally:
        conn.close()

# Flight Operations
def search_flights(departure_city, arrival_city, departure_date):
    """Search for flights based on criteria"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.*, a.airline_name, a.airline_code
            FROM flights f
            JOIN airlines a ON f.airline_id = a.airline_id
            WHERE f.departure_city = ? AND f.arrival_city = ? 
            AND f.departure_date = ? AND f.status = 'ACTIVE'
            AND f.available_seats > 0
            ORDER BY f.departure_time
        ''', (departure_city, arrival_city, departure_date))
        
        flights = cursor.fetchall()
        return [dict(flight) for flight in flights]
        
    except Exception as e:
        print(f"Error searching flights: {e}")
        return []
    finally:
        conn.close()

def get_flight_by_id(flight_id):
    """Get flight information by flight ID"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.*, a.airline_name, a.airline_code
            FROM flights f
            JOIN airlines a ON f.airline_id = a.airline_id
            WHERE f.flight_id = ?
        ''', (flight_id,))
        
        flight = cursor.fetchone()
        return dict(flight) if flight else None
        
    except Exception as e:
        print(f"Error fetching flight: {e}")
        return None
    finally:
        conn.close()

def create_flight(flight_number, airline_id, departure_city, arrival_city, 
                 departure_date, departure_time, arrival_date, arrival_time,
                 total_seats, price):
    """Create a new flight"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO flights (flight_number, airline_id, departure_city, arrival_city,
                               departure_date, departure_time, arrival_date, arrival_time,
                               total_seats, available_seats, price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (flight_number, airline_id, departure_city, arrival_city,
              departure_date, departure_time, arrival_date, arrival_time,
              total_seats, total_seats, price))
        
        conn.commit()
        return cursor.lastrowid
        
    except Exception as e:
        print(f"Error creating flight: {e}")
        return None
    finally:
        conn.close()

def update_flight_seats(flight_id, seats_change):
    """Update available seats for a flight"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE flights 
            SET available_seats = available_seats + ?
            WHERE flight_id = ? AND available_seats + ? >= 0
        ''', (seats_change, flight_id, seats_change))
        
        conn.commit()
        return cursor.rowcount > 0
        
    except Exception as e:
        print(f"Error updating flight seats: {e}")
        return False
    finally:
        conn.close()

def get_all_flights():
    """Get all flights for admin view"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT f.*, a.airline_name, a.airline_code
            FROM flights f
            JOIN airlines a ON f.airline_id = a.airline_id
            ORDER BY f.departure_date, f.departure_time
        ''')
        
        flights = cursor.fetchall()
        return [dict(flight) for flight in flights]
        
    except Exception as e:
        print(f"Error fetching all flights: {e}")
        return []
    finally:
        conn.close()

# Booking Operations
def create_booking(user_id, flight_id, passenger_name, passenger_email, 
                  passenger_phone, total_amount):
    """Create a new booking"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        
        # Check if seats are available
        cursor.execute('SELECT available_seats FROM flights WHERE flight_id = ?', (flight_id,))
        flight = cursor.fetchone()
        
        if not flight or flight['available_seats'] <= 0:
            return None
        
        # Generate seat number (simple implementation)
        cursor.execute('SELECT COUNT(*) as booked FROM bookings WHERE flight_id = ? AND booking_status = "CONFIRMED"', (flight_id,))
        booked_count = cursor.fetchone()['booked']
        seat_number = f"{chr(65 + (booked_count // 6))}{(booked_count % 6) + 1}"
        
        # Create booking
        cursor.execute('''
            INSERT INTO bookings (user_id, flight_id, passenger_name, passenger_email,
                                passenger_phone, seat_number, total_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, flight_id, passenger_name, passenger_email, 
              passenger_phone, seat_number, total_amount))
        
        booking_id = cursor.lastrowid
        
        # Update available seats
        cursor.execute('UPDATE flights SET available_seats = available_seats - 1 WHERE flight_id = ?', (flight_id,))
        
        conn.commit()
        return booking_id
        
    except Exception as e:
        print(f"Error creating booking: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

def get_user_bookings(user_id):
    """Get all bookings for a user"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT b.*, f.flight_number, f.departure_city, f.arrival_city,
                   f.departure_date, f.departure_time, f.arrival_time,
                   a.airline_name
            FROM bookings b
            JOIN flights f ON b.flight_id = f.flight_id
            JOIN airlines a ON f.airline_id = a.airline_id
            WHERE b.user_id = ?
            ORDER BY b.booking_date DESC
        ''', (user_id,))
        
        bookings = cursor.fetchall()
        return [dict(booking) for booking in bookings]
        
    except Exception as e:
        print(f"Error fetching user bookings: {e}")
        return []
    finally:
        conn.close()

def cancel_booking(booking_id):
    """Cancel a booking and release the seat"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Get booking details
        cursor.execute('SELECT flight_id, booking_status FROM bookings WHERE booking_id = ?', (booking_id,))
        booking = cursor.fetchone()
        
        if not booking or booking['booking_status'] != 'CONFIRMED':
            return False
        
        # Update booking status
        cursor.execute('UPDATE bookings SET booking_status = "CANCELLED" WHERE booking_id = ?', (booking_id,))
        
        # Release the seat
        cursor.execute('UPDATE flights SET available_seats = available_seats + 1 WHERE flight_id = ?', 
                      (booking['flight_id'],))
        
        conn.commit()
        return True
        
    except Exception as e:
        print(f"Error cancelling booking: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_bookings():
    """Get all bookings for admin view"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT b.*, f.flight_number, f.departure_city, f.arrival_city,
                   f.departure_date, u.username, u.email as user_email
            FROM bookings b
            JOIN flights f ON b.flight_id = f.flight_id
            JOIN users u ON b.user_id = u.user_id
            ORDER BY b.booking_date DESC
        ''')
        
        bookings = cursor.fetchall()
        return [dict(booking) for booking in bookings]
        
    except Exception as e:
        print(f"Error fetching all bookings: {e}")
        return []
    finally:
        conn.close()

# Airline Operations
def get_all_airlines():
    """Get all airlines"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM airlines ORDER BY airline_name')
        airlines = cursor.fetchall()
        return [dict(airline) for airline in airlines]
        
    except Exception as e:
        print(f"Error fetching airlines: {e}")
        return []
    finally:
        conn.close()

def create_airline(airline_code, airline_name, country):
    """Create a new airline"""
    conn = get_db_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO airlines (airline_code, airline_name, country)
            VALUES (?, ?, ?)
        ''', (airline_code, airline_name, country))
        
        conn.commit()
        return cursor.lastrowid
        
    except sqlite3.IntegrityError as e:
        print(f"Airline creation error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None
    finally:
        conn.close()

def get_airline_options():
    """Get airline options for dropdowns"""
    airlines = get_all_airlines()
    return [(airline['airline_id'], f"{airline['airline_name']} ({airline['airline_code']})") 
            for airline in airlines]