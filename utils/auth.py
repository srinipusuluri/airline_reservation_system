import streamlit as st
from database.db_operations import authenticate_user, get_user_by_id

def init_session_state():
    """Initialize session state variables"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'is_admin' not in st.session_state:
        st.session_state.is_admin = False
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'home'
    if 'selected_flight' not in st.session_state:
        st.session_state.selected_flight = None
    if 'booking_data' not in st.session_state:
        st.session_state.booking_data = {}

def login_user(username, password):
    """Authenticate and login user"""
    user = authenticate_user(username, password)
    if user:
        st.session_state.logged_in = True
        st.session_state.user_id = user['user_id']
        st.session_state.username = user['username']
        st.session_state.is_admin = user['is_admin']
        st.session_state.current_page = 'dashboard'
        return True
    return False

def logout_user():
    """Logout user and clear session"""
    # Clear all session state
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    
    # Reinitialize session state
    init_session_state()
    st.rerun()

def is_logged_in():
    """Check if user is logged in"""
    return st.session_state.get('logged_in', False)

def is_admin():
    """Check if current user is admin"""
    return st.session_state.get('is_admin', False)

def get_current_user():
    """Get current user information"""
    if is_logged_in():
        return get_user_by_id(st.session_state.user_id)
    return None

def require_login():
    """Decorator to require login for certain pages"""
    if not is_logged_in():
        st.error("Please log in to access this page.")
        st.session_state.current_page = 'login'
        st.rerun()

def require_admin():
    """Decorator to require admin access"""
    if not is_logged_in():
        st.error("Please log in to access this page.")
        st.session_state.current_page = 'login'
        st.rerun()
    elif not is_admin():
        st.error("Admin access required.")
        st.session_state.current_page = 'dashboard'
        st.rerun()

def show_user_info():
    """Display current user information in sidebar"""
    if is_logged_in():
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"**Logged in as:** {st.session_state.username}")
        if is_admin():
            st.sidebar.markdown("**Role:** Administrator")
        
        if st.sidebar.button("Logout"):
            logout_user()