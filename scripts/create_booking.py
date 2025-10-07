#!/usr/bin/env python3
import sys
import json
import os

# Add the parent directory to the path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_operations import create_booking, get_user_by_id, get_flight_by_id, authenticate_user

def main():
    if len(sys.argv) < 5:
        print("Usage: create_booking.py <username> <flight_id> <passenger_name> <passenger_email>", file=sys.stderr)
        sys.exit(1)

    username = sys.argv[1]

    try:
        flight_id = int(sys.argv[2])
    except ValueError:
        print("Error: flight_id must be an integer", file=sys.stderr)
        sys.exit(1)

    passenger_name = sys.argv[3]
    passenger_email = sys.argv[4]

    try:
        # Get user by username - we need user_id for booking
        # Since we don't have a direct username lookup, try authenticate (but we don't check password)
        # Actually, let's use the username to find the user
        from database.db_setup import get_db_connection
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT user_id, username FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()

        if not user:
            print("Error: User not found", file=sys.stderr)
            sys.exit(1)

        user_id = user['user_id']

        # Get flight details to get the price
        flight = get_flight_by_id(flight_id)
        if not flight:
            print("Error: Flight not found", file=sys.stderr)
            sys.exit(1)

        total_amount = flight['price']

        # Create booking
        booking_id = create_booking(
            user_id=user_id,
            flight_id=flight_id,
            passenger_name=passenger_name,
            passenger_email=passenger_email,
            passenger_phone=None,  # Optional
            total_amount=total_amount
        )

        if booking_id:
            # Return booking details
            booking_result = {
                'booking_id': booking_id,
                'user_id': user_id,
                'flight_id': flight_id,
                'passenger_name': passenger_name,
                'passenger_email': passenger_email,
                'total_amount': total_amount,
                'status': 'success'
            }
            print(json.dumps(booking_result, indent=2, default=str))
        else:
            print("Error: Could not create booking (no seats available)", file=sys.stderr)
            sys.exit(1)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
