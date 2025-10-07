import streamlit as st
from database.db_operations import create_user
from utils.auth import login_user
from utils.validators import validate_registration_data
from utils.helpers import show_success_message, show_error_message

def show_login_page():
    """Display the login and registration page"""
    st.title("✈️ Airline Reservation System")
    st.markdown("---")
    
    # Create tabs for login and registration
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        show_login_form()
    
    with tab2:
        show_registration_form()

def show_login_form():
    """Display the login form"""
    st.header("Login to Your Account")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            login_button = st.form_submit_button("Login", use_container_width=True)
        with col2:
            demo_button = st.form_submit_button("Demo Login", use_container_width=True)
        
        if login_button:
            if username and password:
                if login_user(username, password):
                    show_success_message("Login successful!")
                    st.rerun()
                else:
                    show_error_message("Invalid username or password")
            else:
                show_error_message("Please enter both username and password")
        
        if demo_button:
            # Demo login with sample user
            if login_user("john_doe", "password123"):
                show_success_message("Demo login successful!")
                st.rerun()
            else:
                show_error_message("Demo user not found. Please run the sample data script first.")
    
    # Demo credentials info
    st.markdown("---")
    st.info("""
    **Demo Credentials:**
    - Regular User: `john_doe` / `password123`
    - Admin User: `admin` / `admin123`
    
    *Note: Run the sample data script first if demo login doesn't work.*
    """)

def show_registration_form():
    """Display the registration form"""
    st.header("Create New Account")
    
    with st.form("registration_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            first_name = st.text_input("First Name*")
            last_name = st.text_input("Last Name*")
            username = st.text_input("Username*")
        
        with col2:
            email = st.text_input("Email*")
            phone = st.text_input("Phone Number (optional)")
            st.write("")  # Spacing
        
        password = st.text_input("Password*", type="password")
        confirm_password = st.text_input("Confirm Password*", type="password")
        
        register_button = st.form_submit_button("Create Account", use_container_width=True)
        
        if register_button:
            # Validate input
            errors = validate_registration_data(
                username, email, password, confirm_password, 
                first_name, last_name, phone
            )
            
            if errors:
                for error in errors:
                    show_error_message(error)
            else:
                # Create user
                user_id = create_user(
                    username=username.strip(),
                    email=email.strip().lower(),
                    password=password,
                    first_name=first_name.strip(),
                    last_name=last_name.strip(),
                    phone=phone.strip() if phone else None
                )
                
                if user_id:
                    show_success_message("Account created successfully! Please login with your credentials.")
                    # Clear form by rerunning
                    st.rerun()
                else:
                    show_error_message("Failed to create account. Username or email may already exist.")
    
    st.markdown("*Required fields")

def show_forgot_password():
    """Display forgot password form (placeholder for future implementation)"""
    st.markdown("---")
    if st.button("Forgot Password?"):
        st.info("Password reset functionality will be implemented in a future version.")