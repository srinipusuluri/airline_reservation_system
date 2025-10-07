import re
from datetime import datetime, date

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate phone number format"""
    if not phone:
        return True  # Phone is optional
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if it's a valid US phone number (10 digits)
    return len(digits_only) == 10

def validate_password(password):
    """Validate password strength"""
    errors = []
    
    if len(password) < 6:
        errors.append("Password must be at least 6 characters long")
    
    if not re.search(r'[A-Za-z]', password):
        errors.append("Password must contain at least one letter")
    
    return errors

def validate_registration_data(username, email, password, confirm_password, first_name, last_name, phone=None):
    """Validate user registration data"""
    errors = []
    
    # Username validation
    if not username or len(username.strip()) < 3:
        errors.append("Username must be at least 3 characters long")
    elif not re.match(r'^[a-zA-Z0-9_]+$', username):
        errors.append("Username can only contain letters, numbers, and underscores")
    
    # Email validation
    if not email or not validate_email(email):
        errors.append("Please enter a valid email address")
    
    # Password validation
    password_errors = validate_password(password)
    errors.extend(password_errors)
    
    # Confirm password
    if password != confirm_password:
        errors.append("Passwords do not match")
    
    # Name validation
    if not first_name or len(first_name.strip()) < 1:
        errors.append("First name is required")
    
    if not last_name or len(last_name.strip()) < 1:
        errors.append("Last name is required")
    
    # Phone validation
    if phone and not validate_phone(phone):
        errors.append("Please enter a valid 10-digit phone number")
    
    return errors

def validate_flight_search(departure_city, arrival_city, departure_date):
    """Validate flight search parameters"""
    errors = []
    
    if not departure_city or len(departure_city.strip()) < 2:
        errors.append("Departure city is required")
    
    if not arrival_city or len(arrival_city.strip()) < 2:
        errors.append("Arrival city is required")
    
    if departure_city and arrival_city and departure_city.lower().strip() == arrival_city.lower().strip():
        errors.append("Departure and arrival cities must be different")
    
    if not departure_date:
        errors.append("Departure date is required")
    elif departure_date < date.today():
        errors.append("Departure date cannot be in the past")
    
    return errors

def validate_passenger_info(passenger_name, passenger_email, passenger_phone=None):
    """Validate passenger information"""
    errors = []
    
    if not passenger_name or len(passenger_name.strip()) < 2:
        errors.append("Passenger name is required (minimum 2 characters)")
    
    if not passenger_email or not validate_email(passenger_email):
        errors.append("Please enter a valid passenger email address")
    
    if passenger_phone and not validate_phone(passenger_phone):
        errors.append("Please enter a valid 10-digit phone number")
    
    return errors

def validate_flight_data(flight_number, departure_city, arrival_city, departure_date, 
                        departure_time, arrival_date, arrival_time, total_seats, price):
    """Validate flight creation data"""
    errors = []
    
    # Flight number validation
    if not flight_number or len(flight_number.strip()) < 3:
        errors.append("Flight number is required (minimum 3 characters)")
    
    # Cities validation
    if not departure_city or len(departure_city.strip()) < 2:
        errors.append("Departure city is required")
    
    if not arrival_city or len(arrival_city.strip()) < 2:
        errors.append("Arrival city is required")
    
    if departure_city and arrival_city and departure_city.lower().strip() == arrival_city.lower().strip():
        errors.append("Departure and arrival cities must be different")
    
    # Date validation
    if not departure_date:
        errors.append("Departure date is required")
    elif departure_date < date.today():
        errors.append("Departure date cannot be in the past")
    
    if not arrival_date:
        errors.append("Arrival date is required")
    elif arrival_date < departure_date:
        errors.append("Arrival date cannot be before departure date")
    
    # Time validation
    if departure_date == arrival_date and departure_time and arrival_time:
        if departure_time >= arrival_time:
            errors.append("Arrival time must be after departure time for same-day flights")
    
    # Seats validation
    if not total_seats or total_seats < 1:
        errors.append("Total seats must be at least 1")
    elif total_seats > 500:
        errors.append("Total seats cannot exceed 500")
    
    # Price validation
    if not price or price <= 0:
        errors.append("Price must be greater than 0")
    elif price > 10000:
        errors.append("Price cannot exceed $10,000")
    
    return errors

def sanitize_input(input_string):
    """Sanitize user input to prevent XSS and other attacks"""
    if not input_string:
        return ""
    
    # Remove potentially harmful characters
    sanitized = re.sub(r'[<>"\']', '', str(input_string).strip())
    return sanitized

def validate_airline_data(airline_code, airline_name, country):
    """Validate airline creation data"""
    errors = []
    
    if not airline_code or len(airline_code.strip()) < 2:
        errors.append("Airline code is required (minimum 2 characters)")
    elif len(airline_code.strip()) > 3:
        errors.append("Airline code cannot exceed 3 characters")
    
    if not airline_name or len(airline_name.strip()) < 3:
        errors.append("Airline name is required (minimum 3 characters)")
    
    if country and len(country.strip()) < 2:
        errors.append("Country name must be at least 2 characters")
    
    return errors

def format_phone_number(phone):
    """Format phone number for display"""
    if not phone:
        return ""
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    if len(digits_only) == 10:
        return f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
    
    return phone

def format_currency(amount):
    """Format currency for display"""
    try:
        return f"${float(amount):.2f}"
    except (ValueError, TypeError):
        return "$0.00"