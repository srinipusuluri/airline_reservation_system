# ✈️ Airline Reservation System

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/SQLite-3.0+-green.svg)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A comprehensive airline ticket reservation system built with Python and Streamlit. This application provides a complete booking experience for customers and a powerful admin panel for flight management.

![Airline Reservation System](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)

## 🌟 Features

### 👥 For Customers
- **🔐 User Registration & Authentication** - Secure account creation and login
- **🔍 Flight Search** - Search flights by route and date with filtering options
- **✈️ Flight Booking** - Complete booking process with passenger details
- **📱 Booking Management** - View, manage, and cancel bookings
- **📊 User Dashboard** - Personal dashboard with booking history and profile management

### 🛠️ For Administrators
- **📈 Admin Dashboard** - Overview of system statistics and recent activity
- **✈️ Flight Management** - Add, view, and manage flight schedules
- **📋 Booking Management** - View all bookings and system analytics
- **🏢 Airline Management** - Add and manage airline information
- **📊 System Statistics** - Comprehensive analytics and reporting

## 🚀 Demo

### Live Demo Accounts
| Role | Username | Password |
|------|----------|----------|
| **Regular User** | `john_doe` | `password123` |
| **Administrator** | `admin` | `admin123` |

## 🛠️ Technology Stack

- **Frontend**: [Streamlit](https://streamlit.io/) - Python web framework
- **Backend**: Python with SQLite database
- **Authentication**: bcrypt password hashing with session management
- **Database**: SQLite with relational schema
- **Styling**: Custom CSS with Streamlit components

## 📋 Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/airline-reservation-system.git
cd airline-reservation-system
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv airline_env

# Activate virtual environment
# On Windows:
airline_env\Scripts\activate
# On macOS/Linux:
source airline_env/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
# Populate database with sample data
python database/sample_data.py
```

### 5. Run the Application
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## 📖 User Guide

### 🎯 Getting Started
1. **Registration**: Create a new account or use demo credentials
2. **Login**: Access your account with username and password
3. **Search Flights**: Use the search page to find available flights
4. **Book Flights**: Select a flight and complete the booking process
5. **Manage Bookings**: View and manage your bookings in the dashboard

### 🔍 Flight Search
- Enter departure and arrival cities
- Select your preferred departure date
- Use filters to sort results by price, time, or duration
- Click "Select" on your preferred flight to proceed with booking

### 📝 Booking Process
1. **Flight Selection**: Choose your flight from search results
2. **Passenger Information**: Enter passenger details and contact information
3. **Confirmation**: Review booking details and confirm
4. **Success**: Receive booking confirmation with details

### 📊 Dashboard Features
- **My Bookings**: View all your flight bookings
- **Profile**: Update your personal information
- **Quick Actions**: Access frequently used features
- **Booking History**: Detailed view of past and upcoming flights

### 🛠️ Admin Panel (Admin Users Only)
- **Dashboard**: System overview and statistics
- **Flight Management**: Add new flights and view existing ones
- **Booking Management**: View all customer bookings
- **Airline Management**: Add and manage airline information
- **System Statistics**: Analytics and performance metrics

## 🗂️ Project Structure

```
airline_reservation_system/
├── 📄 app.py                 # Main Streamlit application
├── 📄 requirements.txt       # Python dependencies
├── 📄 README.md             # Project documentation
├── 📁 database/
│   ├── 📄 __init__.py
│   ├── 📄 db_setup.py       # Database initialization
│   ├── 📄 db_operations.py  # CRUD operations
│   └── 📄 sample_data.py    # Sample data insertion
├── 📁 utils/
│   ├── 📄 __init__.py
│   ├── 📄 auth.py           # Authentication utilities
│   ├── 📄 validators.py     # Input validation
│   └── 📄 helpers.py        # Helper functions
└── 📁 pages/
    ├── 📄 __init__.py
    ├── 📄 login.py          # Login/Register page
    ├── 📄 search_flights.py # Flight search
    ├── 📄 booking.py        # Booking interface
    ├── 📄 dashboard.py      # User dashboard
    └── 📄 admin.py          # Admin panel
```

## ⚙️ Configuration

### Database Configuration
The application uses SQLite by default. The database file (`airline_reservation.db`) is created automatically in the project directory.

### Environment Variables (Optional)
```bash
export DB_PATH="custom/path/to/database.db"
export DEBUG="True"  # Enable debug mode
```

## 🧪 Testing

### Manual Testing Checklist
- [x] User registration and login
- [x] Flight search functionality
- [x] Booking process (end-to-end)
- [x] Booking cancellation
- [x] Admin panel access and features
- [x] Data validation and error handling

### Sample Test Scenarios
1. **User Registration**: Create account with valid/invalid data
2. **Flight Search**: Search with various criteria and filters
3. **Booking Flow**: Complete booking process with different scenarios
4. **Admin Functions**: Add flights, view bookings, manage airlines

## 🐛 Troubleshooting

<details>
<summary>Common Issues</summary>

### Database Connection Error
- Ensure the database directory is writable
- Run the sample data script to initialize the database
- Check file permissions

### Import Errors
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Ensure you're in the correct directory
- Check Python path configuration

### Login Issues
- Use the provided demo credentials
- Ensure the database is initialized with sample data
- Check for case-sensitive username/password

### Streamlit Issues
- Clear browser cache
- Try a different browser
- Restart the Streamlit server

</details>

## 🔒 Security Features

- **🔐 Password Hashing**: bcrypt encryption for secure password storage
- **✅ Input Validation**: Comprehensive validation for all user inputs
- **🛡️ SQL Injection Prevention**: Parameterized queries throughout
- **🔑 Session Management**: Secure session handling with Streamlit
- **👤 Role-Based Access**: Admin and user role separation

## 🚀 Future Enhancements

- [ ] **💳 Payment Integration**: Real payment processing
- [ ] **📧 Email Notifications**: Booking confirmations and updates
- [ ] **🪑 Seat Selection**: Interactive seat map selection
- [ ] **🌍 Multi-city Flights**: Complex itinerary support
- [ ] **📱 Mobile App**: React Native or Flutter mobile application
- [ ] **🔌 API Endpoints**: RESTful API for third-party integrations
- [ ] **📡 Real-time Updates**: Live flight status and pricing
- [ ] **🤖 ML Analytics**: Machine learning for pricing and recommendations

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/yourprofile)

## 🙏 Acknowledgments

- [Streamlit](https://streamlit.io/) for the amazing web framework
- [SQLite](https://www.sqlite.org/) for the lightweight database
- [bcrypt](https://pypi.org/project/bcrypt/) for secure password hashing

## 📞 Support

If you have any questions or need help with the project, please:

1. Check the [Issues](https://github.com/yourusername/airline-reservation-system/issues) page
2. Create a new issue if your problem isn't already listed
3. Provide detailed information about your environment and the issue

---

<div align="center">

**⭐ Star this repository if you found it helpful!**

Made with ❤️ and Python

</div>