#!/usr/bin/env python3
import sys
import json
import os

# Add the parent directory to the path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_operations import cancel_booking

def main():
    if len(sys.argv) < 2:
        print("Usage: cancel_booking.py <booking_id>", file=sys.stderr)
        sys.exit(1)

    try:
        booking_id = int(sys.argv[1])
    except ValueError:
        print("Error: booking_id must be an integer", file=sys.stderr)
        sys.exit(1)

    try:
        success = cancel_booking(booking_id)

        # Return true for success, false for failure
        print("true" if success else "false")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
