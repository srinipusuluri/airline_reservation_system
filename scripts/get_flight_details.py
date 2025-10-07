#!/usr/bin/env python3
import sys
import json
import os

# Add the parent directory to the path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_operations import get_flight_by_id

def main():
    if len(sys.argv) < 2:
        print("Usage: get_flight_details.py <flight_id>", file=sys.stderr)
        sys.exit(1)

    try:
        flight_id = int(sys.argv[1])
    except ValueError:
        print("Error: flight_id must be an integer", file=sys.stderr)
        sys.exit(1)

    try:
        flight = get_flight_by_id(flight_id)

        if flight:
            # Convert to dictionary if needed and ensure serializable
            flight_dict = dict(flight)
            print(json.dumps(flight_dict, indent=2, default=str))
        else:
            print("null")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
