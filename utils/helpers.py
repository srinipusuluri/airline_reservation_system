import streamlit as st
from datetime import datetime, date, time
import pandas as pd

def format_date(date_obj):
    """Format date for display"""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
        except ValueError:
            return date_obj
    
    if isinstance(date_obj, date):
        return date_obj.strftime('%B %d, %Y')
    
    return str(date_obj)

def format_time(time_obj):
    """Format time for display"""
    if isinstance(time_obj, str):
        try:
            time_obj = datetime.strptime(time_obj, '%H:%M:%S').time()
        except ValueError:
            try:
                time_obj = datetime.strptime(time_obj, '%H:%M').time()
            except ValueError:
                return time_obj
    
    if isinstance(time_obj, time):
        return time_obj.strftime('%I:%M %p')
    
    return str(time_obj)

def format_datetime(datetime_obj):
    """Format datetime for display"""
    if isinstance(datetime_obj, str):
        try:
            datetime_obj = datetime.strptime(datetime_obj, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return datetime_obj
    
    if isinstance(datetime_obj, datetime):
        return datetime_obj.strftime('%B %d, %Y at %I:%M %p')
    
    return str(datetime_obj)

def calculate_flight_duration(departure_time, arrival_time, departure_date=None, arrival_date=None):
    """Calculate flight duration"""
    try:
        # If dates are provided, use them
        if departure_date and arrival_date:
            if isinstance(departure_date, str):
                departure_date = datetime.strptime(departure_date, '%Y-%m-%d').date()
            if isinstance(arrival_date, str):
                arrival_date = datetime.strptime(arrival_date, '%Y-%m-%d').date()
            
            # Convert times to datetime objects
            if isinstance(departure_time, str):
                departure_time = datetime.strptime(departure_time, '%H:%M:%S').time()
            if isinstance(arrival_time, str):
                arrival_time = datetime.strptime(arrival_time, '%H:%M:%S').time()
            
            departure_datetime = datetime.combine(departure_date, departure_time)
            arrival_datetime = datetime.combine(arrival_date, arrival_time)
            
            duration = arrival_datetime - departure_datetime
            
            # Convert to hours and minutes
            total_minutes = int(duration.total_seconds() / 60)
            hours = total_minutes // 60
            minutes = total_minutes % 60
            
            if hours > 0:
                return f"{hours}h {minutes}m"
            else:
                return f"{minutes}m"
    
    except Exception as e:
        return "N/A"
    
    return "N/A"

def display_flight_card(flight, show_select_button=True, button_key_prefix="select"):
    """Display a flight information card"""
    with st.container():
        # Create a card-like appearance
        st.markdown("""
        <div style="
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
            background: #f9f9f9;
        ">
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns([2, 3, 2, 1])
        
        with col1:
            st.markdown(f"**{flight['flight_number']}**")
            st.markdown(f"*{flight['airline_name']}*")
        
        with col2:
            st.markdown(f"**{flight['departure_city']} → {flight['arrival_city']}**")
            departure_time = format_time(flight['departure_time'])
            arrival_time = format_time(flight['arrival_time'])
            st.markdown(f"{departure_time} - {arrival_time}")
            
            # Calculate and show duration
            duration = calculate_flight_duration(
                flight['departure_time'], 
                flight['arrival_time'],
                flight['departure_date'],
                flight['arrival_date']
            )
            st.markdown(f"*Duration: {duration}*")
        
        with col3:
            st.markdown(f"**${flight['price']:.2f}**")
            seats_left = flight['available_seats']
            if seats_left > 10:
                st.markdown(f"✅ {seats_left} seats available")
            elif seats_left > 0:
                st.markdown(f"⚠️ Only {seats_left} seats left")
            else:
                st.markdown("❌ Sold out")
        
        with col4:
            if show_select_button and flight['available_seats'] > 0:
                if st.button("Select", key=f"{button_key_prefix}_{flight['flight_id']}"):
                    st.session_state.selected_flight = flight
                    st.session_state.current_page = 'booking'
                    st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)

def display_booking_card(booking, show_cancel_button=True):
    """Display a booking information card"""
    with st.container():
        st.markdown("""
        <div style="
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
            background: #f0f8ff;
        ">
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.markdown(f"**Booking #{booking['booking_id']}**")
            st.markdown(f"Flight: {booking['flight_number']}")
            st.markdown(f"Passenger: {booking['passenger_name']}")
            st.markdown(f"Seat: {booking['seat_number']}")
        
        with col2:
            st.markdown(f"**{booking['departure_city']} → {booking['arrival_city']}**")
            departure_date = format_date(booking['departure_date'])
            departure_time = format_time(booking['departure_time'])
            st.markdown(f"Date: {departure_date}")
            st.markdown(f"Time: {departure_time}")
            st.markdown(f"Amount: ${booking['total_amount']:.2f}")
        
        with col3:
            status = booking['booking_status']
            if status == 'CONFIRMED':
                st.markdown("✅ **Confirmed**")
            elif status == 'CANCELLED':
                st.markdown("❌ **Cancelled**")
            else:
                st.markdown(f"**{status}**")
            
            if show_cancel_button and status == 'CONFIRMED':
                if st.button("Cancel", key=f"cancel_{booking['booking_id']}"):
                    return booking['booking_id']
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    return None

def show_success_message(message):
    """Display a success message"""
    st.success(f"✅ {message}")

def show_error_message(message):
    """Display an error message"""
    st.error(f"❌ {message}")

def show_warning_message(message):
    """Display a warning message"""
    st.warning(f"⚠️ {message}")

def show_info_message(message):
    """Display an info message"""
    st.info(f"ℹ️ {message}")

def create_flights_dataframe(flights):
    """Create a pandas DataFrame from flights data for display"""
    if not flights:
        return pd.DataFrame()
    
    df_data = []
    for flight in flights:
        df_data.append({
            'Flight': flight['flight_number'],
            'Airline': flight['airline_name'],
            'Route': f"{flight['departure_city']} → {flight['arrival_city']}",
            'Date': format_date(flight['departure_date']),
            'Departure': format_time(flight['departure_time']),
            'Arrival': format_time(flight['arrival_time']),
            'Price': f"${flight['price']:.2f}",
            'Available Seats': flight['available_seats'],
            'Status': flight['status']
        })
    
    return pd.DataFrame(df_data)

def create_bookings_dataframe(bookings):
    """Create a pandas DataFrame from bookings data for display"""
    if not bookings:
        return pd.DataFrame()
    
    df_data = []
    for booking in bookings:
        df_data.append({
            'Booking ID': booking['booking_id'],
            'Flight': booking['flight_number'],
            'Passenger': booking['passenger_name'],
            'Route': f"{booking['departure_city']} → {booking['arrival_city']}",
            'Date': format_date(booking['departure_date']),
            'Seat': booking['seat_number'],
            'Amount': f"${booking['total_amount']:.2f}",
            'Status': booking['booking_status'],
            'Booked On': format_datetime(booking['booking_date'])
        })
    
    return pd.DataFrame(df_data)

def get_popular_cities():
    """Get list of popular cities for dropdowns"""
    return [
        'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix',
        'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose',
        'Austin', 'Jacksonville', 'Fort Worth', 'Columbus', 'Charlotte',
        'San Francisco', 'Indianapolis', 'Seattle', 'Denver', 'Washington',
        'Boston', 'El Paso', 'Nashville', 'Detroit', 'Oklahoma City',
        'Portland', 'Las Vegas', 'Memphis', 'Louisville', 'Baltimore',
        'Milwaukee', 'Albuquerque', 'Tucson', 'Fresno', 'Sacramento',
        'Mesa', 'Kansas City', 'Atlanta', 'Long Beach', 'Colorado Springs',
        'Raleigh', 'Miami', 'Virginia Beach', 'Omaha', 'Oakland',
        'Minneapolis', 'Tulsa', 'Arlington', 'Tampa', 'New Orleans'
    ]

def validate_and_format_input(input_value, input_type="text"):
    """Validate and format user input"""
    if input_type == "text":
        return input_value.strip() if input_value else ""
    elif input_type == "email":
        return input_value.lower().strip() if input_value else ""
    elif input_type == "phone":
        # Remove all non-digit characters and format
        if input_value:
            digits_only = ''.join(filter(str.isdigit, input_value))
            if len(digits_only) == 10:
                return f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
        return input_value
    
    return input_value

def format_currency(amount):
    """Format currency for display"""
    try:
        return f"${float(amount):.2f}"
    except (ValueError, TypeError):
        return "$0.00"