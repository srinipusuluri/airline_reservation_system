import streamlit as st
from datetime import date, timedelta
from database.db_operations import search_flights
from utils.validators import validate_flight_search
from utils.helpers import (
    show_error_message, show_info_message, display_flight_card, 
    get_popular_cities
)

def show_search_flights_page():
    """Display the flight search page"""
    st.title("🔍 Search Flights")
    st.markdown("---")
    
    # Search form
    show_search_form()
    
    # Display search results if available
    if 'search_results' in st.session_state and st.session_state.search_results is not None:
        show_search_results()

def show_search_form():
    """Display the flight search form"""
    st.header("Find Your Perfect Flight")
    
    with st.form("flight_search_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Departure city with autocomplete
            departure_city = st.selectbox(
                "From (Departure City)*",
                options=[""] + get_popular_cities(),
                index=0,
                help="Select your departure city"
            )
            
            # Allow custom input
            if departure_city == "":
                departure_city = st.text_input("Or enter departure city manually*")
        
        with col2:
            # Arrival city with autocomplete
            arrival_city = st.selectbox(
                "To (Arrival City)*",
                options=[""] + get_popular_cities(),
                index=0,
                help="Select your destination city"
            )
            
            # Allow custom input
            if arrival_city == "":
                arrival_city = st.text_input("Or enter arrival city manually*")
        
        with col3:
            # Departure date
            min_date = date.today()
            max_date = date.today() + timedelta(days=365)
            departure_date = st.date_input(
                "Departure Date*",
                min_value=min_date,
                max_value=max_date,
                value=min_date,
                help="Select your departure date"
            )
        
        # Search button
        search_button = st.form_submit_button("🔍 Search Flights", use_container_width=True)
        
        if search_button:
            # Validate input
            errors = validate_flight_search(departure_city, arrival_city, departure_date)
            
            if errors:
                for error in errors:
                    show_error_message(error)
            else:
                # Perform search
                with st.spinner("Searching for flights..."):
                    flights = search_flights(
                        departure_city.strip(),
                        arrival_city.strip(),
                        departure_date
                    )
                    
                    st.session_state.search_results = flights
                    st.session_state.search_params = {
                        'departure_city': departure_city.strip(),
                        'arrival_city': arrival_city.strip(),
                        'departure_date': departure_date
                    }
                    
                    st.rerun()
    
    # Quick search suggestions
    show_quick_search_suggestions()

def show_search_results():
    """Display search results"""
    flights = st.session_state.search_results
    params = st.session_state.search_params
    
    st.markdown("---")
    st.header("Search Results")
    
    # Display search parameters
    st.markdown(f"""
    **Search:** {params['departure_city']} → {params['arrival_city']} 
    on {params['departure_date'].strftime('%B %d, %Y')}
    """)
    
    if not flights:
        show_no_flights_found()
        return
    
    # Display number of flights found
    st.success(f"Found {len(flights)} flight(s)")
    
    # Sort options
    col1, col2 = st.columns([3, 1])
    with col2:
        sort_option = st.selectbox(
            "Sort by:",
            options=["Price (Low to High)", "Price (High to Low)", "Departure Time", "Duration"],
            index=0
        )
    
    # Sort flights based on selection
    sorted_flights = sort_flights(flights, sort_option)
    
    # Display flights
    st.markdown("### Available Flights")
    
    for flight in sorted_flights:
        display_flight_card(flight, show_select_button=True, button_key_prefix="search")
    
    # Clear search button
    if st.button("🔄 New Search"):
        clear_search_results()
        st.rerun()

def show_no_flights_found():
    """Display message when no flights are found"""
    st.warning("No flights found for your search criteria.")
    
    st.markdown("""
    **Suggestions:**
    - Try different dates
    - Check if city names are spelled correctly
    - Consider nearby airports
    - Try searching for one-way flights
    """)
    
    # Suggest alternative dates
    params = st.session_state.search_params
    st.markdown("### Try Alternative Dates")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        prev_date = params['departure_date'] - timedelta(days=1)
        if prev_date >= date.today():
            if st.button(f"← {prev_date.strftime('%b %d')}", key="prev_date"):
                search_alternative_date(prev_date)
    
    with col2:
        if st.button("🔄 New Search", key="new_search_no_results"):
            clear_search_results()
            st.rerun()
    
    with col3:
        next_date = params['departure_date'] + timedelta(days=1)
        if st.button(f"{next_date.strftime('%b %d')} →", key="next_date"):
            search_alternative_date(next_date)

def search_alternative_date(new_date):
    """Search for flights on an alternative date"""
    params = st.session_state.search_params
    
    with st.spinner("Searching alternative date..."):
        flights = search_flights(
            params['departure_city'],
            params['arrival_city'],
            new_date
        )
        
        st.session_state.search_results = flights
        st.session_state.search_params['departure_date'] = new_date
        st.rerun()

def sort_flights(flights, sort_option):
    """Sort flights based on the selected option"""
    if sort_option == "Price (Low to High)":
        return sorted(flights, key=lambda x: x['price'])
    elif sort_option == "Price (High to Low)":
        return sorted(flights, key=lambda x: x['price'], reverse=True)
    elif sort_option == "Departure Time":
        return sorted(flights, key=lambda x: x['departure_time'])
    elif sort_option == "Duration":
        # For now, sort by departure time as duration calculation is complex
        return sorted(flights, key=lambda x: x['departure_time'])
    else:
        return flights

def show_quick_search_suggestions():
    """Display quick search suggestions"""
    st.markdown("---")
    st.markdown("### Popular Routes")
    
    popular_routes = [
        ("New York", "Los Angeles"),
        ("Chicago", "Miami"),
        ("San Francisco", "Seattle"),
        ("Dallas", "Las Vegas"),
        ("Boston", "Atlanta")
    ]
    
    cols = st.columns(len(popular_routes))
    
    for i, (departure, arrival) in enumerate(popular_routes):
        with cols[i]:
            if st.button(f"{departure}\n→ {arrival}", key=f"quick_{i}"):
                # Set search parameters and perform search
                tomorrow = date.today() + timedelta(days=1)
                
                with st.spinner("Searching..."):
                    flights = search_flights(departure, arrival, tomorrow)
                    
                    st.session_state.search_results = flights
                    st.session_state.search_params = {
                        'departure_city': departure,
                        'arrival_city': arrival,
                        'departure_date': tomorrow
                    }
                    st.rerun()

def clear_search_results():
    """Clear search results from session state"""
    if 'search_results' in st.session_state:
        del st.session_state.search_results
    if 'search_params' in st.session_state:
        del st.session_state.search_params

def show_search_tips():
    """Display search tips and information"""
    with st.expander("💡 Search Tips"):
        st.markdown("""
        **Getting the best results:**
        - Book in advance for better prices
        - Be flexible with dates for more options
        - Consider nearby airports
        - Check different times of day
        
        **Popular travel times:**
        - Morning flights (6 AM - 12 PM): Business travelers
        - Afternoon flights (12 PM - 6 PM): Leisure travelers
        - Evening flights (6 PM - 12 AM): Budget-conscious travelers
        """)