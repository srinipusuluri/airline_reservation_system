import streamlit as st
import sys
import os

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.auth import init_session_state, is_logged_in, is_admin, show_user_info
from pages.login import show_login_page
from pages.search_flights import show_search_flights_page
from pages.booking import show_booking_page
from pages.dashboard import show_dashboard_page
from pages.admin import show_admin_page

def main():
    """Main application function"""
    # Configure page
    st.set_page_config(
        page_title="Airline Reservation System",
        page_icon="✈️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    init_session_state()
    
    # Custom CSS
    load_custom_css()
    
    # Show sidebar navigation
    show_sidebar()
    
    # Route to appropriate page
    route_to_page()

def load_custom_css():
    """Load custom CSS styling"""
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .flight-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: #f9f9f9;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .booking-summary {
        background: #e8f5e8;
        border: 1px solid #4caf50;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #ddd;
        text-align: center;
    }
    
    .sidebar .sidebar-content {
        background: #f0f2f6;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom button styling */
    .stButton > button {
        border-radius: 5px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    
    .stButton > button:hover {
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    </style>
    """, unsafe_allow_html=True)

def show_sidebar():
    """Display sidebar navigation"""
    with st.sidebar:
        st.markdown("# ✈️ Navigation")
        
        if is_logged_in():
            # Logged in user navigation
            show_logged_in_navigation()
        else:
            # Guest navigation
            show_guest_navigation()
        
        # Show user info if logged in
        show_user_info()
        
        # Footer
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        **Airline Reservation System**
        
        A demo application built with:
        - 🐍 Python
        - 🎈 Streamlit
        - 🗄️ SQLite
        
        *Version 1.0*
        """)

def show_logged_in_navigation():
    """Show navigation for logged in users"""
    # Main navigation
    if st.button("🏠 Dashboard", use_container_width=True):
        st.session_state.current_page = 'dashboard'
        st.rerun()
    
    if st.button("🔍 Search Flights", use_container_width=True):
        st.session_state.current_page = 'search'
        st.rerun()
    
    if st.button("📱 My Bookings", use_container_width=True):
        st.session_state.current_page = 'dashboard'
        st.rerun()
    
    # Admin navigation
    if is_admin():
        st.markdown("---")
        st.markdown("**Admin Panel**")
        
        if st.button("🛠️ Admin Dashboard", use_container_width=True):
            st.session_state.current_page = 'admin'
            st.rerun()
    
    # Quick actions
    st.markdown("---")
    st.markdown("**Quick Actions**")
    
    if 'selected_flight' in st.session_state and st.session_state.selected_flight:
        if st.button("✈️ Complete Booking", use_container_width=True):
            st.session_state.current_page = 'booking'
            st.rerun()

def show_guest_navigation():
    """Show navigation for guest users"""
    st.markdown("**Welcome, Guest!**")
    st.markdown("Please log in to access all features.")
    
    if st.button("🔑 Login / Register", use_container_width=True):
        st.session_state.current_page = 'login'
        st.rerun()
    
    # Demo information
    st.markdown("---")
    st.markdown("**Demo Information**")
    st.info("""
    **Try the demo:**
    - Username: `john_doe`
    - Password: `password123`
    
    **Admin access:**
    - Username: `admin`
    - Password: `admin123`
    """)

def route_to_page():
    """Route to the appropriate page based on current_page state"""
    current_page = st.session_state.get('current_page', 'home')
    
    if not is_logged_in() and current_page not in ['login', 'home']:
        # Redirect to login if not authenticated
        current_page = 'login'
        st.session_state.current_page = 'login'
    
    # Route to pages
    if current_page == 'login' or current_page == 'home':
        if is_logged_in():
            show_dashboard_page()
        else:
            show_login_page()
    
    elif current_page == 'dashboard':
        show_dashboard_page()
    
    elif current_page == 'search':
        show_search_flights_page()
    
    elif current_page == 'booking':
        show_booking_page()
    
    elif current_page == 'admin':
        if is_admin():
            show_admin_page()
        else:
            st.error("Admin access required.")
            st.session_state.current_page = 'dashboard'
            st.rerun()
    
    else:
        # Default to dashboard if logged in, login if not
        if is_logged_in():
            show_dashboard_page()
        else:
            show_login_page()

def show_system_status():
    """Show system status in sidebar"""
    with st.sidebar:
        st.markdown("---")
        st.markdown("### System Status")
        
        # Check database connection
        try:
            from database.db_setup import get_db_connection
            conn = get_db_connection()
            if conn:
                conn.close()
                st.success("🟢 Database: Online")
            else:
                st.error("🔴 Database: Offline")
        except Exception as e:
            st.error("🔴 Database: Error")
        
        # Show current session info
        if is_logged_in():
            st.info(f"👤 User: {st.session_state.username}")
            if is_admin():
                st.info("🛠️ Admin Mode")

def initialize_app():
    """Initialize the application with sample data if needed"""
    try:
        from database.db_setup import get_db_connection
        from database.sample_data import populate_sample_data
        
        # Check if database exists and has data
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM airlines")
            airline_count = cursor.fetchone()[0]
            conn.close()
            
            # If no airlines exist, populate sample data
            if airline_count == 0:
                with st.spinner("Initializing database with sample data..."):
                    populate_sample_data()
                st.success("Database initialized with sample data!")
                st.rerun()
    
    except Exception as e:
        st.error(f"Database initialization error: {e}")
        st.info("Please run the sample data script manually.")

# Error handling wrapper
def safe_main():
    """Main function with error handling"""
    try:
        # Initialize app on first run
        if 'app_initialized' not in st.session_state:
            initialize_app()
            st.session_state.app_initialized = True
        
        main()
    
    except Exception as e:
        st.error("An unexpected error occurred.")
        st.error(f"Error details: {str(e)}")
        
        # Show debug info in development
        if st.checkbox("Show debug information"):
            import traceback
            st.code(traceback.format_exc())
        
        # Reset button
        if st.button("Reset Application"):
            # Clear all session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

if __name__ == "__main__":
    safe_main()