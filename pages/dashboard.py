import streamlit as st
from database.db_operations import get_user_bookings, cancel_booking, get_user_by_id
from utils.auth import require_login, get_current_user
from utils.helpers import (
    show_success_message, show_error_message, show_info_message,
    display_booking_card, format_date, format_time, format_currency,
    create_bookings_dataframe
)

def show_dashboard_page():
    """Display the user dashboard page"""
    require_login()
    
    st.title("📊 My Dashboard")
    st.markdown("---")
    
    # Welcome message
    user = get_current_user()
    if user:
        st.markdown(f"### Welcome back, {user['first_name']}! ✈️")
    
    # Dashboard tabs
    tab1, tab2, tab3 = st.tabs(["My Bookings", "Profile", "Quick Actions"])
    
    with tab1:
        show_my_bookings()
    
    with tab2:
        show_profile_section()
    
    with tab3:
        show_quick_actions()

def show_my_bookings():
    """Display user's bookings"""
    st.header("My Flight Bookings")
    
    # Get user bookings
    bookings = get_user_bookings(st.session_state.user_id)
    
    if not bookings:
        show_no_bookings()
        return
    
    # Booking statistics
    show_booking_statistics(bookings)
    
    # Filter options
    show_booking_filters(bookings)
    
    # Display bookings
    filtered_bookings = apply_booking_filters(bookings)
    display_bookings(filtered_bookings)

def show_no_bookings():
    """Display message when user has no bookings"""
    st.info("You don't have any bookings yet.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔍 Search Flights", use_container_width=True):
            st.session_state.current_page = 'search'
            st.rerun()
    
    with col2:
        if st.button("📖 Browse Popular Routes", use_container_width=True):
            st.session_state.current_page = 'search'
            st.rerun()

def show_booking_statistics(bookings):
    """Display booking statistics"""
    # Calculate statistics
    total_bookings = len(bookings)
    confirmed_bookings = len([b for b in bookings if b['booking_status'] == 'CONFIRMED'])
    cancelled_bookings = len([b for b in bookings if b['booking_status'] == 'CANCELLED'])
    total_spent = sum(float(b['total_amount']) for b in bookings if b['booking_status'] == 'CONFIRMED')
    
    # Display statistics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Bookings", total_bookings)
    
    with col2:
        st.metric("Confirmed", confirmed_bookings)
    
    with col3:
        st.metric("Cancelled", cancelled_bookings)
    
    with col4:
        st.metric("Total Spent", format_currency(total_spent))

def show_booking_filters(bookings):
    """Display booking filter options"""
    st.markdown("### Filter Bookings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Status filter
        status_options = ["All"] + list(set(b['booking_status'] for b in bookings))
        selected_status = st.selectbox("Status", status_options, key="booking_status_filter")
    
    with col2:
        # Date range filter
        date_filter = st.selectbox(
            "Time Period",
            ["All Time", "Upcoming", "Past", "This Month", "Last 3 Months"],
            key="booking_date_filter"
        )
    
    with col3:
        # Sort options
        sort_option = st.selectbox(
            "Sort By",
            ["Booking Date (Newest)", "Booking Date (Oldest)", "Flight Date", "Amount"],
            key="booking_sort_filter"
        )
    
    # Store filter values in session state
    st.session_state.booking_filters = {
        'status': selected_status,
        'date_range': date_filter,
        'sort': sort_option
    }

def apply_booking_filters(bookings):
    """Apply filters to bookings"""
    if 'booking_filters' not in st.session_state:
        return bookings
    
    filters = st.session_state.booking_filters
    filtered_bookings = bookings.copy()
    
    # Status filter
    if filters['status'] != "All":
        filtered_bookings = [b for b in filtered_bookings if b['booking_status'] == filters['status']]
    
    # Date range filter
    from datetime import datetime, date
    today = date.today()
    
    if filters['date_range'] == "Upcoming":
        filtered_bookings = [b for b in filtered_bookings 
                           if datetime.strptime(b['departure_date'], '%Y-%m-%d').date() >= today]
    elif filters['date_range'] == "Past":
        filtered_bookings = [b for b in filtered_bookings 
                           if datetime.strptime(b['departure_date'], '%Y-%m-%d').date() < today]
    
    # Sort bookings
    if filters['sort'] == "Booking Date (Newest)":
        filtered_bookings.sort(key=lambda x: x['booking_date'], reverse=True)
    elif filters['sort'] == "Booking Date (Oldest)":
        filtered_bookings.sort(key=lambda x: x['booking_date'])
    elif filters['sort'] == "Flight Date":
        filtered_bookings.sort(key=lambda x: x['departure_date'])
    elif filters['sort'] == "Amount":
        filtered_bookings.sort(key=lambda x: float(x['total_amount']), reverse=True)
    
    return filtered_bookings

def display_bookings(bookings):
    """Display bookings with action buttons"""
    st.markdown("---")
    
    if not bookings:
        st.info("No bookings match your filter criteria.")
        return
    
    st.markdown(f"### Showing {len(bookings)} booking(s)")
    
    # Display view options
    view_option = st.radio(
        "View as:",
        ["Cards", "Table"],
        horizontal=True,
        key="booking_view_option"
    )
    
    if view_option == "Cards":
        display_bookings_as_cards(bookings)
    else:
        display_bookings_as_table(bookings)

def display_bookings_as_cards(bookings):
    """Display bookings as cards"""
    for booking in bookings:
        cancelled_booking_id = display_booking_card(booking, show_cancel_button=True)
        
        if cancelled_booking_id:
            # Process cancellation
            if cancel_booking(cancelled_booking_id):
                show_success_message(f"Booking #{cancelled_booking_id} has been cancelled successfully.")
                st.rerun()
            else:
                show_error_message("Failed to cancel booking. Please try again.")

def display_bookings_as_table(bookings):
    """Display bookings as a table"""
    df = create_bookings_dataframe(bookings)
    
    if not df.empty:
        st.dataframe(df, use_container_width=True)
        
        # Action buttons for confirmed bookings
        confirmed_bookings = [b for b in bookings if b['booking_status'] == 'CONFIRMED']
        
        if confirmed_bookings:
            st.markdown("### Quick Actions")
            
            # Select booking to cancel
            booking_options = [(b['booking_id'], f"Booking #{b['booking_id']} - {b['flight_number']}") 
                             for b in confirmed_bookings]
            
            if booking_options:
                selected_booking_id = st.selectbox(
                    "Select booking to cancel:",
                    options=[None] + [b[0] for b in booking_options],
                    format_func=lambda x: "Select a booking..." if x is None else 
                                next(b[1] for b in booking_options if b[0] == x),
                    key="cancel_booking_select"
                )
                
                if selected_booking_id and st.button("Cancel Selected Booking", type="secondary"):
                    if cancel_booking(selected_booking_id):
                        show_success_message(f"Booking #{selected_booking_id} has been cancelled successfully.")
                        st.rerun()
                    else:
                        show_error_message("Failed to cancel booking. Please try again.")

def show_profile_section():
    """Display user profile section"""
    st.header("My Profile")
    
    user = get_current_user()
    if not user:
        show_error_message("Unable to load profile information.")
        return
    
    # Display current profile information
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Personal Information:**")
        st.markdown(f"- **Name:** {user['first_name']} {user['last_name']}")
        st.markdown(f"- **Username:** {user['username']}")
        st.markdown(f"- **Email:** {user['email']}")
        if user['phone']:
            st.markdown(f"- **Phone:** {user['phone']}")
        st.markdown(f"- **Member Since:** {format_date(user['created_at'][:10])}")
    
    with col2:
        st.markdown("**Account Status:**")
        if user['is_admin']:
            st.markdown("- **Role:** Administrator 👑")
        else:
            st.markdown("- **Role:** Regular User")
        st.markdown("- **Status:** Active ✅")
    
    # Profile update form
    st.markdown("---")
    st.markdown("### Update Profile")
    
    with st.form("update_profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            new_first_name = st.text_input("First Name", value=user['first_name'])
            new_last_name = st.text_input("Last Name", value=user['last_name'])
        
        with col2:
            new_email = st.text_input("Email", value=user['email'])
            new_phone = st.text_input("Phone", value=user['phone'] or "")
        
        if st.form_submit_button("Update Profile"):
            # Here you would implement profile update functionality
            show_info_message("Profile update functionality will be implemented in a future version.")

def show_quick_actions():
    """Display quick action buttons"""
    st.header("Quick Actions")
    
    # Action buttons in a grid
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Booking Actions")
        
        if st.button("🔍 Search New Flights", use_container_width=True):
            st.session_state.current_page = 'search'
            st.rerun()
        
        if st.button("📱 View My Bookings", use_container_width=True):
            # Scroll to bookings tab (simulated by rerunning)
            st.rerun()
        
        if st.button("📧 Contact Support", use_container_width=True):
            show_contact_support()
    
    with col2:
        st.markdown("### Account Actions")
        
        if st.button("👤 Update Profile", use_container_width=True):
            # Switch to profile tab (simulated)
            st.rerun()
        
        if st.button("🔒 Change Password", use_container_width=True):
            show_info_message("Password change functionality will be implemented in a future version.")
        
        if st.button("📊 Booking History", use_container_width=True):
            # Show detailed booking history
            show_booking_history()

def show_contact_support():
    """Display contact support information"""
    st.markdown("---")
    st.markdown("### Contact Support")
    
    st.info("""
    **Need Help?**
    
    📧 **Email:** support@airline-reservation.com
    📞 **Phone:** 1-800-FLY-HELP (1-800-359-4357)
    🕐 **Hours:** 24/7 Customer Support
    
    **Common Issues:**
    - Booking modifications
    - Cancellation requests
    - Refund inquiries
    - Technical support
    """)

def show_booking_history():
    """Display detailed booking history"""
    st.markdown("---")
    st.markdown("### Detailed Booking History")
    
    bookings = get_user_bookings(st.session_state.user_id)
    
    if bookings:
        # Group bookings by month
        from collections import defaultdict
        from datetime import datetime
        
        bookings_by_month = defaultdict(list)
        
        for booking in bookings:
            booking_date = datetime.strptime(booking['booking_date'][:10], '%Y-%m-%d')
            month_key = booking_date.strftime('%Y-%m')
            bookings_by_month[month_key].append(booking)
        
        # Display by month
        for month_key in sorted(bookings_by_month.keys(), reverse=True):
            month_name = datetime.strptime(month_key, '%Y-%m').strftime('%B %Y')
            month_bookings = bookings_by_month[month_key]
            
            with st.expander(f"{month_name} ({len(month_bookings)} bookings)"):
                for booking in month_bookings:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown(f"**{booking['flight_number']}**")
                        st.markdown(f"{booking['departure_city']} → {booking['arrival_city']}")
                    
                    with col2:
                        st.markdown(f"Date: {format_date(booking['departure_date'])}")
                        st.markdown(f"Status: {booking['booking_status']}")
                    
                    with col3:
                        st.markdown(f"Amount: {format_currency(booking['total_amount'])}")
                        st.markdown(f"Seat: {booking['seat_number']}")
                    
                    st.markdown("---")
    else:
        st.info("No booking history available.")