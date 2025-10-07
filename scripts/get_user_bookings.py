#!/usr/bin/env python3
import sys
import json
import os

# Add the parent directory to the path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def main():
    if len(sys.argv) < 2:
        print("Usage: get_user_bookings.py <username>", file=sys.stderr)
        sys.exit(1)

    username = sys.argv[1]

    try:
        # Get user by username to get user_id
        from database.db_setup import get_db_connection
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()

        if not user:
            print("Error: User not found", file=sys.stderr)
            sys.exit(1)

        user_id = user['user_id']

        # Import here to avoid circular imports
        from database.db_operations import get_user_bookings

        bookings = get_user_bookings(user_id)

        # Convert to dictionaries if needed
        result = []
        for booking in bookings:
            booking_dict = dict(booking)
            result.append(booking_dict)

        print(json.dumps(result, indent=2, default=str))

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
