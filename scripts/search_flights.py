#!/usr/bin/env python3
import sys
import json
import os

# Add the parent directory to the path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_operations import search_flights

def main():
    if len(sys.argv) < 4:
        print("Usage: search_flights.py <departure_city> <arrival_city> <departure_date>", file=sys.stderr)
        sys.exit(1)

    departure_city = sys.argv[1]
    arrival_city = sys.argv[2]
    departure_date = sys.argv[3]

    try:
        flights = search_flights(departure_city, arrival_city, departure_date)

        # Convert flight objects to dictionaries if they aren't already
        result = []
        for flight in flights:
            flight_dict = dict(flight)
            result.append(flight_dict)

        print(json.dumps(result, indent=2, default=str))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
