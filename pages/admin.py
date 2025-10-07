import streamlit as st
from datetime import date, time, timedelta
from database.db_operations import (
    get_all_flights, create_flight, get_all_bookings, get_all_airlines,
    create_airline, get_airline_options
)
from utils.auth import require_admin
from utils.validators import validate_flight_data, validate_airline_data
from utils.helpers import (
    show_success_message, show_error_message, show_info_message,
    create_flights_dataframe, create_bookings_dataframe, format_currency
)

def show_admin_page():
    """Display the admin panel"""
    require_admin()
    
    st.title("🛠️ Admin Panel")
    st.markdown("---")
    
    # Admin tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Dashboard", "Flight Management", "Booking Management", 
        "Airline Management", "System Stats"
    ])
    
    with tab1:
        show_admin_dashboard()
    
    with tab2:
        show_flight_management()
    
    with tab3:
        show_booking_management()
    
    with tab4:
        show_airline_management()
    
    with tab5:
        show_system_statistics()

def show_admin_dashboard():
    """Display admin dashboard overview"""
    st.header("Admin Dashboard Overview")
    
    # Get data for overview
    flights = get_all_flights()
    bookings = get_all_bookings()
    airlines = get_all_airlines()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Flights", len(flights))
    
    with col2:
        confirmed_bookings = len([b for b in bookings if b['booking_status'] == 'CONFIRMED'])
        st.metric("Active Bookings", confirmed_bookings)
    
    with col3:
        st.metric("Airlines", len(airlines))
    
    with col4:
        total_revenue = sum(float(b['total_amount']) for b in bookings if b['booking_status'] == 'CONFIRMED')
        st.metric("Total Revenue", format_currency(total_revenue))
    
    # Recent activity
    st.markdown("---")
    st.markdown("### Recent Activity")
    
    # Recent bookings
    recent_bookings = sorted(bookings, key=lambda x: x['booking_date'], reverse=True)[:5]
    
    if recent_bookings:
        st.markdown("**Recent Bookings:**")
        for booking in recent_bookings:
            st.markdown(f"- Booking #{booking['booking_id']} - {booking['flight_number']} - {booking['passenger_name']} - {booking['booking_status']}")
    else:
        st.info("No recent bookings.")
    
    # Quick actions
    st.markdown("---")
    st.markdown("### Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("➕ Add New Flight", use_container_width=True):
            st.session_state.admin_action = 'add_flight'
            st.rerun()
    
    with col2:
        if st.button("✈️ Add New Airline", use_container_width=True):
            st.session_state.admin_action = 'add_airline'
            st.rerun()
    
    with col3:
        if st.button("📊 View Full Stats", use_container_width=True):
            st.session_state.admin_action = 'view_stats'
            st.rerun()

def show_flight_management():
    """Display flight management interface"""
    st.header("Flight Management")
    
    # Flight management tabs
    flight_tab1, flight_tab2 = st.tabs(["Add Flight", "View/Edit Flights"])
    
    with flight_tab1:
        show_add_flight_form()
    
    with flight_tab2:
        show_flights_list()

def show_add_flight_form():
    """Display add flight form"""
    st.subheader("Add New Flight")
    
    with st.form("add_flight_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            flight_number = st.text_input("Flight Number*", help="e.g., AA101, DL205")
            
            # Airline selection
            airline_options = get_airline_options()
            if not airline_options:
                st.error("No airlines available. Please add an airline first.")
                st.form_submit_button("Add Flight", disabled=True)
                return
            
            airline_id = st.selectbox(
                "Airline*",
                options=[opt[0] for opt in airline_options],
                format_func=lambda x: next(opt[1] for opt in airline_options if opt[0] == x)
            )
            
            departure_city = st.text_input("Departure City*")
            arrival_city = st.text_input("Arrival City*")
        
        with col2:
            departure_date = st.date_input(
                "Departure Date*",
                min_value=date.today(),
                value=date.today() + timedelta(days=1)
            )
            
            departure_time = st.time_input("Departure Time*", value=time(9, 0))
            
            arrival_date = st.date_input(
                "Arrival Date*",
                min_value=date.today(),
                value=date.today() + timedelta(days=1)
            )
            
            arrival_time = st.time_input("Arrival Time*", value=time(12, 0))
        
        col3, col4 = st.columns(2)
        
        with col3:
            total_seats = st.number_input(
                "Total Seats*",
                min_value=1,
                max_value=500,
                value=180,
                help="Maximum 500 seats"
            )
        
        with col4:
            price = st.number_input(
                "Price ($)*",
                min_value=0.01,
                max_value=10000.0,
                value=299.99,
                step=0.01,
                help="Price in USD"
            )
        
        if st.form_submit_button("Add Flight", use_container_width=True):
            # Validate flight data
            errors = validate_flight_data(
                flight_number, departure_city, arrival_city,
                departure_date, departure_time, arrival_date, arrival_time,
                total_seats, price
            )
            
            if errors:
                for error in errors:
                    show_error_message(error)
            else:
                # Create flight
                flight_id = create_flight(
                    flight_number=flight_number.strip().upper(),
                    airline_id=airline_id,
                    departure_city=departure_city.strip(),
                    arrival_city=arrival_city.strip(),
                    departure_date=departure_date,
                    departure_time=departure_time,
                    arrival_date=arrival_date,
                    arrival_time=arrival_time,
                    total_seats=total_seats,
                    price=price
                )
                
                if flight_id:
                    show_success_message(f"Flight {flight_number} created successfully! (ID: {flight_id})")
                    st.rerun()
                else:
                    show_error_message("Failed to create flight. Flight number may already exist.")

def show_flights_list():
    """Display list of all flights"""
    st.subheader("All Flights")
    
    flights = get_all_flights()
    
    if not flights:
        st.info("No flights available.")
        return
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "ACTIVE", "INACTIVE"],
            key="flight_status_filter"
        )
    
    with col2:
        airline_filter = st.selectbox(
            "Filter by Airline",
            ["All"] + list(set(f['airline_name'] for f in flights)),
            key="flight_airline_filter"
        )
    
    with col3:
        sort_option = st.selectbox(
            "Sort by",
            ["Flight Number", "Departure Date", "Price", "Available Seats"],
            key="flight_sort_option"
        )
    
    # Apply filters
    filtered_flights = flights.copy()
    
    if status_filter != "All":
        filtered_flights = [f for f in filtered_flights if f['status'] == status_filter]
    
    if airline_filter != "All":
        filtered_flights = [f for f in filtered_flights if f['airline_name'] == airline_filter]
    
    # Sort flights
    if sort_option == "Flight Number":
        filtered_flights.sort(key=lambda x: x['flight_number'])
    elif sort_option == "Departure Date":
        filtered_flights.sort(key=lambda x: x['departure_date'])
    elif sort_option == "Price":
        filtered_flights.sort(key=lambda x: float(x['price']))
    elif sort_option == "Available Seats":
        filtered_flights.sort(key=lambda x: x['available_seats'], reverse=True)
    
    # Display flights table
    if filtered_flights:
        df = create_flights_dataframe(filtered_flights)
        st.dataframe(df, use_container_width=True)
        
        st.info(f"Showing {len(filtered_flights)} of {len(flights)} flights")
    else:
        st.warning("No flights match the selected filters.")

def show_booking_management():
    """Display booking management interface"""
    st.header("Booking Management")
    
    bookings = get_all_bookings()
    
    if not bookings:
        st.info("No bookings available.")
        return
    
    # Booking statistics
    col1, col2, col3, col4 = st.columns(4)
    
    confirmed = len([b for b in bookings if b['booking_status'] == 'CONFIRMED'])
    cancelled = len([b for b in bookings if b['booking_status'] == 'CANCELLED'])
    total_revenue = sum(float(b['total_amount']) for b in bookings if b['booking_status'] == 'CONFIRMED')
    
    with col1:
        st.metric("Total Bookings", len(bookings))
    
    with col2:
        st.metric("Confirmed", confirmed)
    
    with col3:
        st.metric("Cancelled", cancelled)
    
    with col4:
        st.metric("Revenue", format_currency(total_revenue))
    
    # Filter options
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "CONFIRMED", "CANCELLED"],
            key="booking_status_filter"
        )
    
    with col2:
        date_filter = st.selectbox(
            "Filter by Date",
            ["All Time", "Today", "This Week", "This Month"],
            key="booking_date_filter"
        )
    
    with col3:
        sort_option = st.selectbox(
            "Sort by",
            ["Booking Date (Newest)", "Booking Date (Oldest)", "Amount", "Flight Date"],
            key="booking_sort_option"
        )
    
    # Apply filters and display
    filtered_bookings = apply_admin_booking_filters(bookings, status_filter, date_filter, sort_option)
    
    if filtered_bookings:
        df = create_bookings_dataframe(filtered_bookings)
        st.dataframe(df, use_container_width=True)
        
        st.info(f"Showing {len(filtered_bookings)} of {len(bookings)} bookings")
    else:
        st.warning("No bookings match the selected filters.")

def apply_admin_booking_filters(bookings, status_filter, date_filter, sort_option):
    """Apply filters to bookings for admin view"""
    filtered_bookings = bookings.copy()
    
    # Status filter
    if status_filter != "All":
        filtered_bookings = [b for b in filtered_bookings if b['booking_status'] == status_filter]
    
    # Date filter (simplified implementation)
    from datetime import datetime
    
    if date_filter == "Today":
        today = datetime.now().date()
        filtered_bookings = [b for b in filtered_bookings 
                           if datetime.strptime(b['booking_date'][:10], '%Y-%m-%d').date() == today]
    
    # Sort bookings
    if sort_option == "Booking Date (Newest)":
        filtered_bookings.sort(key=lambda x: x['booking_date'], reverse=True)
    elif sort_option == "Booking Date (Oldest)":
        filtered_bookings.sort(key=lambda x: x['booking_date'])
    elif sort_option == "Amount":
        filtered_bookings.sort(key=lambda x: float(x['total_amount']), reverse=True)
    elif sort_option == "Flight Date":
        filtered_bookings.sort(key=lambda x: x['departure_date'])
    
    return filtered_bookings

def show_airline_management():
    """Display airline management interface"""
    st.header("Airline Management")
    
    # Airline management tabs
    airline_tab1, airline_tab2 = st.tabs(["Add Airline", "View Airlines"])
    
    with airline_tab1:
        show_add_airline_form()
    
    with airline_tab2:
        show_airlines_list()

def show_add_airline_form():
    """Display add airline form"""
    st.subheader("Add New Airline")
    
    with st.form("add_airline_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            airline_code = st.text_input(
                "Airline Code*",
                max_chars=3,
                help="2-3 character airline code (e.g., AA, DL, UA)"
            )
            airline_name = st.text_input("Airline Name*", help="Full airline name")
        
        with col2:
            country = st.text_input("Country", help="Country of origin (optional)")
        
        if st.form_submit_button("Add Airline", use_container_width=True):
            # Validate airline data
            errors = validate_airline_data(airline_code, airline_name, country)
            
            if errors:
                for error in errors:
                    show_error_message(error)
            else:
                # Create airline
                airline_id = create_airline(
                    airline_code=airline_code.strip().upper(),
                    airline_name=airline_name.strip(),
                    country=country.strip() if country else None
                )
                
                if airline_id:
                    show_success_message(f"Airline {airline_name} ({airline_code}) created successfully!")
                    st.rerun()
                else:
                    show_error_message("Failed to create airline. Airline code may already exist.")

def show_airlines_list():
    """Display list of all airlines"""
    st.subheader("All Airlines")
    
    airlines = get_all_airlines()
    
    if not airlines:
        st.info("No airlines available.")
        return
    
    # Display airlines in a table format
    for airline in airlines:
        col1, col2, col3 = st.columns([1, 3, 2])
        
        with col1:
            st.markdown(f"**{airline['airline_code']}**")
        
        with col2:
            st.markdown(f"{airline['airline_name']}")
        
        with col3:
            st.markdown(f"{airline['country'] or 'N/A'}")
    
    st.info(f"Total airlines: {len(airlines)}")

def show_system_statistics():
    """Display system statistics and analytics"""
    st.header("System Statistics")
    
    # Get all data
    flights = get_all_flights()
    bookings = get_all_bookings()
    airlines = get_all_airlines()
    
    # Overall statistics
    st.markdown("### Overall Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Flights", len(flights))
        active_flights = len([f for f in flights if f['status'] == 'ACTIVE'])
        st.metric("Active Flights", active_flights)
    
    with col2:
        st.metric("Total Bookings", len(bookings))
        confirmed_bookings = len([b for b in bookings if b['booking_status'] == 'CONFIRMED'])
        st.metric("Confirmed Bookings", confirmed_bookings)
    
    with col3:
        st.metric("Total Airlines", len(airlines))
        total_seats = sum(f['total_seats'] for f in flights)
        st.metric("Total Seats", total_seats)
    
    with col4:
        total_revenue = sum(float(b['total_amount']) for b in bookings if b['booking_status'] == 'CONFIRMED')
        st.metric("Total Revenue", format_currency(total_revenue))
        
        if confirmed_bookings > 0:
            avg_booking = total_revenue / confirmed_bookings
            st.metric("Avg Booking Value", format_currency(avg_booking))
    
    # Popular routes
    st.markdown("---")
    st.markdown("### Popular Routes")
    
    if bookings:
        from collections import Counter
        routes = [f"{b['departure_city']} → {b['arrival_city']}" for b in bookings if b['booking_status'] == 'CONFIRMED']
        popular_routes = Counter(routes).most_common(5)
        
        for i, (route, count) in enumerate(popular_routes, 1):
            st.markdown(f"{i}. {route} - {count} bookings")
    else:
        st.info("No booking data available for route analysis.")
    
    # Airline performance
    st.markdown("---")
    st.markdown("### Airline Performance")
    
    if bookings and airlines:
        airline_bookings = {}
        for booking in bookings:
            if booking['booking_status'] == 'CONFIRMED':
                # This is simplified - in reality you'd join with flights table
                airline_bookings[booking['flight_number'][:2]] = airline_bookings.get(booking['flight_number'][:2], 0) + 1
        
        if airline_bookings:
            for airline_code, booking_count in sorted(airline_bookings.items(), key=lambda x: x[1], reverse=True):
                st.markdown(f"- {airline_code}: {booking_count} bookings")
        else:
            st.info("No airline performance data available.")
    else:
        st.info("Insufficient data for airline performance analysis.")