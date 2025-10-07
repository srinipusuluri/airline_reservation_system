import streamlit as st
from database.db_operations import create_booking, get_flight_by_id
from utils.validators import validate_passenger_info
from utils.helpers import (
    show_success_message, show_error_message, show_warning_message,
    format_date, format_time, format_currency
)
from utils.auth import require_login

def show_booking_page():
    """Display the booking page"""
    require_login()
    
    st.title("✈️ Book Your Flight")
    st.markdown("---")
    
    # Check if a flight is selected
    if 'selected_flight' not in st.session_state or not st.session_state.selected_flight:
        show_no_flight_selected()
        return
    
    flight = st.session_state.selected_flight
    
    # Verify flight is still available
    current_flight = get_flight_by_id(flight['flight_id'])
    if not current_flight or current_flight['available_seats'] <= 0:
        show_flight_unavailable()
        return
    
    # Update flight data with current information
    st.session_state.selected_flight = current_flight
    flight = current_flight
    
    # Show booking process
    show_flight_summary(flight)
    
    # Booking steps
    if 'booking_step' not in st.session_state:
        st.session_state.booking_step = 1
    
    if st.session_state.booking_step == 1:
        show_passenger_info_form(flight)
    elif st.session_state.booking_step == 2:
        show_booking_confirmation(flight)
    elif st.session_state.booking_step == 3:
        show_booking_success()

def show_no_flight_selected():
    """Display message when no flight is selected"""
    st.warning("No flight selected for booking.")
    st.markdown("Please search for flights and select one to proceed with booking.")
    
    if st.button("🔍 Search Flights"):
        st.session_state.current_page = 'search'
        st.rerun()

def show_flight_unavailable():
    """Display message when selected flight is no longer available"""
    st.error("Sorry, this flight is no longer available or fully booked.")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔍 Search Again"):
            st.session_state.current_page = 'search'
            if 'selected_flight' in st.session_state:
                del st.session_state.selected_flight
            st.rerun()
    
    with col2:
        if st.button("🏠 Go to Dashboard"):
            st.session_state.current_page = 'dashboard'
            if 'selected_flight' in st.session_state:
                del st.session_state.selected_flight
            st.rerun()

def show_flight_summary(flight):
    """Display flight summary information"""
    st.header("Flight Summary")
    
    # Create a summary card
    with st.container():
        st.markdown("""
        <div style="
            border: 2px solid #4CAF50;
            border-radius: 10px;
            padding: 1.5rem;
            margin: 1rem 0;
            background: linear-gradient(135deg, #f0f8f0 0%, #e8f5e8 100%);
        ">
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"**Flight:** {flight['flight_number']}")
            st.markdown(f"**Airline:** {flight['airline_name']}")
            st.markdown(f"**Aircraft:** {flight['airline_code']}")
        
        with col2:
            st.markdown(f"**Route:** {flight['departure_city']} → {flight['arrival_city']}")
            st.markdown(f"**Date:** {format_date(flight['departure_date'])}")
            st.markdown(f"**Time:** {format_time(flight['departure_time'])} - {format_time(flight['arrival_time'])}")
        
        with col3:
            st.markdown(f"**Price:** {format_currency(flight['price'])}")
            st.markdown(f"**Available Seats:** {flight['available_seats']}")
            
            # Urgency indicator
            if flight['available_seats'] <= 5:
                st.markdown("🔥 **Only few seats left!**")
            elif flight['available_seats'] <= 20:
                st.markdown("⚠️ **Limited availability**")
        
        st.markdown("</div>", unsafe_allow_html=True)

def show_passenger_info_form(flight):
    """Display passenger information form"""
    st.header("Passenger Information")
    st.markdown("Please provide passenger details for the booking.")
    
    with st.form("passenger_info_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            passenger_name = st.text_input(
                "Full Name*",
                help="Enter passenger's full name as it appears on ID"
            )
            passenger_email = st.text_input(
                "Email Address*",
                help="Booking confirmation will be sent to this email"
            )
        
        with col2:
            passenger_phone = st.text_input(
                "Phone Number",
                help="Optional: For booking updates and notifications"
            )
            
            # Special requests
            special_requests = st.text_area(
                "Special Requests (Optional)",
                help="Dietary requirements, wheelchair assistance, etc.",
                max_chars=200
            )
        
        # Terms and conditions
        st.markdown("---")
        terms_accepted = st.checkbox(
            "I accept the terms and conditions and cancellation policy*",
            help="You must accept the terms to proceed"
        )
        
        # Booking summary
        st.markdown("### Booking Summary")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"**Base Price:** {format_currency(flight['price'])}")
            st.markdown("**Taxes & Fees:** $25.00")
        
        with col2:
            total_amount = float(flight['price']) + 25.00
            st.markdown(f"**Total Amount:** {format_currency(total_amount)}")
        
        with col3:
            st.markdown("**Payment:** Pay at confirmation")
        
        # Form submission
        col1, col2 = st.columns(2)
        
        with col1:
            if st.form_submit_button("← Back to Search", use_container_width=True):
                st.session_state.current_page = 'search'
                st.rerun()
        
        with col2:
            continue_button = st.form_submit_button("Continue to Confirmation →", use_container_width=True)
        
        if continue_button:
            # Validate passenger information
            errors = validate_passenger_info(passenger_name, passenger_email, passenger_phone)
            
            if not terms_accepted:
                errors.append("You must accept the terms and conditions")
            
            if errors:
                for error in errors:
                    show_error_message(error)
            else:
                # Store passenger information
                st.session_state.booking_data = {
                    'passenger_name': passenger_name.strip(),
                    'passenger_email': passenger_email.strip().lower(),
                    'passenger_phone': passenger_phone.strip() if passenger_phone else None,
                    'special_requests': special_requests.strip() if special_requests else None,
                    'total_amount': total_amount
                }
                st.session_state.booking_step = 2
                st.rerun()

def show_booking_confirmation(flight):
    """Display booking confirmation page"""
    st.header("Confirm Your Booking")
    
    booking_data = st.session_state.booking_data
    
    # Final booking summary
    st.markdown("### Final Booking Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Flight Information:**")
        st.markdown(f"- Flight: {flight['flight_number']}")
        st.markdown(f"- Route: {flight['departure_city']} → {flight['arrival_city']}")
        st.markdown(f"- Date: {format_date(flight['departure_date'])}")
        st.markdown(f"- Time: {format_time(flight['departure_time'])}")
        st.markdown(f"- Airline: {flight['airline_name']}")
    
    with col2:
        st.markdown("**Passenger Information:**")
        st.markdown(f"- Name: {booking_data['passenger_name']}")
        st.markdown(f"- Email: {booking_data['passenger_email']}")
        if booking_data['passenger_phone']:
            st.markdown(f"- Phone: {booking_data['passenger_phone']}")
        st.markdown(f"- **Total Amount: {format_currency(booking_data['total_amount'])}**")
    
    # Payment information (simulated)
    st.markdown("---")
    st.markdown("### Payment Information")
    st.info("💳 This is a demo system. No actual payment will be processed.")
    
    # Confirmation buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("← Back to Passenger Info", use_container_width=True):
            st.session_state.booking_step = 1
            st.rerun()
    
    with col2:
        if st.button("Cancel Booking", use_container_width=True):
            cancel_booking_process()
    
    with col3:
        if st.button("✅ Confirm Booking", use_container_width=True, type="primary"):
            process_booking(flight, booking_data)

def process_booking(flight, booking_data):
    """Process the booking and create database entry"""
    with st.spinner("Processing your booking..."):
        # Create booking in database
        booking_id = create_booking(
            user_id=st.session_state.user_id,
            flight_id=flight['flight_id'],
            passenger_name=booking_data['passenger_name'],
            passenger_email=booking_data['passenger_email'],
            passenger_phone=booking_data['passenger_phone'],
            total_amount=booking_data['total_amount']
        )
        
        if booking_id:
            # Store booking ID for success page
            st.session_state.booking_id = booking_id
            st.session_state.booking_step = 3
            st.rerun()
        else:
            show_error_message("Booking failed. The flight may be fully booked or unavailable.")
            # Refresh flight data
            current_flight = get_flight_by_id(flight['flight_id'])
            if current_flight:
                st.session_state.selected_flight = current_flight

def show_booking_success():
    """Display booking success page"""
    st.success("🎉 Booking Confirmed!")
    
    booking_id = st.session_state.booking_id
    flight = st.session_state.selected_flight
    booking_data = st.session_state.booking_data
    
    # Booking confirmation details
    st.markdown(f"### Booking Confirmation #{booking_id}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Flight Details:**")
        st.markdown(f"✈️ {flight['flight_number']} - {flight['airline_name']}")
        st.markdown(f"📍 {flight['departure_city']} → {flight['arrival_city']}")
        st.markdown(f"📅 {format_date(flight['departure_date'])}")
        st.markdown(f"🕐 {format_time(flight['departure_time'])}")
    
    with col2:
        st.markdown("**Booking Details:**")
        st.markdown(f"👤 {booking_data['passenger_name']}")
        st.markdown(f"📧 {booking_data['passenger_email']}")
        st.markdown(f"💰 {format_currency(booking_data['total_amount'])}")
        st.markdown(f"🎫 Booking ID: #{booking_id}")
    
    # Important information
    st.markdown("---")
    st.info("""
    **Important Information:**
    - A confirmation email has been sent to your email address
    - Please arrive at the airport at least 2 hours before departure
    - Bring a valid photo ID for check-in
    - You can view and manage this booking in your dashboard
    """)
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📱 View My Bookings", use_container_width=True):
            cleanup_booking_session()
            st.session_state.current_page = 'dashboard'
            st.rerun()
    
    with col2:
        if st.button("🔍 Book Another Flight", use_container_width=True):
            cleanup_booking_session()
            st.session_state.current_page = 'search'
            st.rerun()
    
    with col3:
        if st.button("🏠 Go to Dashboard", use_container_width=True):
            cleanup_booking_session()
            st.session_state.current_page = 'dashboard'
            st.rerun()

def cancel_booking_process():
    """Cancel the booking process"""
    st.warning("Are you sure you want to cancel this booking?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Yes, Cancel Booking"):
            cleanup_booking_session()
            st.session_state.current_page = 'search'
            show_warning_message("Booking cancelled.")
            st.rerun()
    
    with col2:
        if st.button("No, Continue Booking"):
            st.rerun()

def cleanup_booking_session():
    """Clean up booking-related session state"""
    keys_to_remove = ['selected_flight', 'booking_data', 'booking_step', 'booking_id']
    for key in keys_to_remove:
        if key in st.session_state:
            del st.session_state[key]