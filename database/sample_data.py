import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_operations import create_airline, create_flight, create_user
from database.db_setup import initialize_database
from datetime import datetime, date, timedelta

def insert_sample_airlines():
    """Insert sample airline data"""
    airlines = [
        ('AA', 'American Airlines', 'USA'),
        ('DL', 'Delta Air Lines', 'USA'),
        ('UA', 'United Airlines', 'USA'),
        ('BA', 'British Airways', 'UK'),
        ('LH', 'Lufthansa', 'Germany'),
        ('AF', 'Air France', 'France'),
        ('KL', 'KLM Royal Dutch Airlines', 'Netherlands'),
        ('SW', 'Southwest Airlines', 'USA')
    ]
    
    print("Inserting sample airlines...")
    for airline_code, airline_name, country in airlines:
        airline_id = create_airline(airline_code, airline_name, country)
        if airline_id:
            print(f"Created airline: {airline_name} (ID: {airline_id})")
        else:
            print(f"Failed to create airline: {airline_name}")

def insert_sample_flights():
    """Insert sample flight data"""
    # Get dates for the next 30 days
    today = date.today()
    
    flights = [
        # American Airlines flights
        ('AA101', 1, 'New York', 'Los Angeles', today + timedelta(days=1), '08:00', today + timedelta(days=1), '11:30', 180, 299.99),
        ('AA102', 1, 'Los Angeles', 'New York', today + timedelta(days=1), '14:00', today + timedelta(days=1), '22:15', 180, 299.99),
        ('AA201', 1, 'Chicago', 'Miami', today + timedelta(days=2), '09:30', today + timedelta(days=2), '13:45', 160, 249.99),
        ('AA202', 1, 'Miami', 'Chicago', today + timedelta(days=2), '15:30', today + timedelta(days=2), '18:45', 160, 249.99),
        
        # Delta Air Lines flights
        ('DL301', 2, 'Atlanta', 'Seattle', today + timedelta(days=1), '07:15', today + timedelta(days=1), '10:45', 200, 329.99),
        ('DL302', 2, 'Seattle', 'Atlanta', today + timedelta(days=1), '12:30', today + timedelta(days=1), '20:15', 200, 329.99),
        ('DL401', 2, 'Boston', 'San Francisco', today + timedelta(days=3), '10:00', today + timedelta(days=3), '13:30', 175, 389.99),
        ('DL402', 2, 'San Francisco', 'Boston', today + timedelta(days=3), '16:00', today + timedelta(days=3), '00:45', 175, 389.99),
        
        # United Airlines flights
        ('UA501', 3, 'Denver', 'Orlando', today + timedelta(days=2), '11:20', today + timedelta(days=2), '16:30', 190, 279.99),
        ('UA502', 3, 'Orlando', 'Denver', today + timedelta(days=2), '18:00', today + timedelta(days=2), '20:45', 190, 279.99),
        ('UA601', 3, 'Houston', 'Phoenix', today + timedelta(days=4), '13:45', today + timedelta(days=4), '15:30', 150, 199.99),
        ('UA602', 3, 'Phoenix', 'Houston', today + timedelta(days=4), '17:15', today + timedelta(days=4), '21:30', 150, 199.99),
        
        # British Airways flights
        ('BA701', 4, 'London', 'New York', today + timedelta(days=5), '10:30', today + timedelta(days=5), '13:45', 250, 599.99),
        ('BA702', 4, 'New York', 'London', today + timedelta(days=5), '20:15', today + timedelta(days=6), '07:30', 250, 599.99),
        
        # Lufthansa flights
        ('LH801', 5, 'Frankfurt', 'Chicago', today + timedelta(days=6), '14:20', today + timedelta(days=6), '17:45', 280, 649.99),
        ('LH802', 5, 'Chicago', 'Frankfurt', today + timedelta(days=6), '21:30', today + timedelta(days=7), '13:15', 280, 649.99),
        
        # Southwest Airlines flights
        ('SW901', 8, 'Dallas', 'Las Vegas', today + timedelta(days=1), '06:30', today + timedelta(days=1), '07:45', 140, 149.99),
        ('SW902', 8, 'Las Vegas', 'Dallas', today + timedelta(days=1), '09:15', today + timedelta(days=1), '13:30', 140, 149.99),
        ('SW903', 8, 'San Diego', 'Austin', today + timedelta(days=3), '12:00', today + timedelta(days=3), '16:45', 140, 179.99),
        ('SW904', 8, 'Austin', 'San Diego', today + timedelta(days=3), '18:30', today + timedelta(days=3), '20:15', 140, 179.99),
        
        # Additional flights for variety
        ('AA301', 1, 'New York', 'Chicago', today + timedelta(days=7), '08:45', today + timedelta(days=7), '10:30', 160, 189.99),
        ('DL501', 2, 'Los Angeles', 'Miami', today + timedelta(days=8), '11:30', today + timedelta(days=8), '19:15', 180, 349.99),
        ('UA701', 3, 'San Francisco', 'Seattle', today + timedelta(days=9), '14:15', today + timedelta(days=9), '16:45', 120, 159.99),
        ('SW905', 8, 'Phoenix', 'Denver', today + timedelta(days=10), '07:00', today + timedelta(days=10), '09:30', 140, 139.99),
    ]
    
    print("Inserting sample flights...")
    for flight_data in flights:
        flight_number, airline_id, departure_city, arrival_city, departure_date, departure_time, arrival_date, arrival_time, total_seats, price = flight_data
        
        flight_id = create_flight(
            flight_number=flight_number,
            airline_id=airline_id,
            departure_city=departure_city,
            arrival_city=arrival_city,
            departure_date=departure_date,
            departure_time=departure_time,
            arrival_date=arrival_date,
            arrival_time=arrival_time,
            total_seats=total_seats,
            price=price
        )
        
        if flight_id:
            print(f"Created flight: {flight_number} from {departure_city} to {arrival_city} (ID: {flight_id})")
        else:
            print(f"Failed to create flight: {flight_number}")

def insert_sample_users():
    """Insert sample user data including admin user"""
    users = [
        # Admin user
        ('admin', 'admin@airline.com', 'admin123', 'Admin', 'User', '555-0000', True),
        
        # Regular users
        ('john_doe', 'john.doe@email.com', 'password123', 'John', 'Doe', '555-0001', False),
        ('jane_smith', 'jane.smith@email.com', 'password123', 'Jane', 'Smith', '555-0002', False),
        ('mike_johnson', 'mike.johnson@email.com', 'password123', 'Mike', 'Johnson', '555-0003', False),
        ('sarah_wilson', 'sarah.wilson@email.com', 'password123', 'Sarah', 'Wilson', '555-0004', False),
        ('david_brown', 'david.brown@email.com', 'password123', 'David', 'Brown', '555-0005', False),
    ]
    
    print("Inserting sample users...")
    for username, email, password, first_name, last_name, phone, is_admin in users:
        user_id = create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            is_admin=is_admin
        )
        
        if user_id:
            user_type = "Admin" if is_admin else "Regular"
            print(f"Created {user_type} user: {username} (ID: {user_id})")
        else:
            print(f"Failed to create user: {username}")

def populate_sample_data():
    """Populate the database with all sample data"""
    print("Starting sample data population...")
    
    # Initialize database first
    if not initialize_database():
        print("Failed to initialize database!")
        return False
    
    try:
        # Insert data in order (airlines first, then flights, then users)
        insert_sample_airlines()
        print()
        
        insert_sample_flights()
        print()
        
        insert_sample_users()
        print()
        
        print("Sample data population completed successfully!")
        print("\nDefault login credentials:")
        print("Admin: username='admin', password='admin123'")
        print("User: username='john_doe', password='password123'")
        
        return True
        
    except Exception as e:
        print(f"Error populating sample data: {e}")
        return False

if __name__ == "__main__":
    populate_sample_data()