"""
Flight Reservation System
A simple console-based Python application using SQLite.

Run: python flight_reservation.py
Database: flight_reservation.db (created automatically)
"""
import sqlite3
import uuid
from pathlib import Path

DB_FILE = Path(__file__).with_name("flight_reservation.db")

def connect():
    return sqlite3.connect(DB_FILE)

def initialize_database():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS flights (
                flight_id INTEGER PRIMARY KEY,
                airline TEXT NOT NULL,
                source TEXT NOT NULL,
                destination TEXT NOT NULL,
                departure TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0),
                total_seats INTEGER NOT NULL CHECK(total_seats > 0),
                available_seats INTEGER NOT NULL CHECK(available_seats >= 0)
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                pnr TEXT PRIMARY KEY,
                passenger_name TEXT NOT NULL,
                age INTEGER NOT NULL CHECK(age > 0),
                phone TEXT NOT NULL,
                flight_id INTEGER NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('CONFIRMED','CANCELLED')),
                FOREIGN KEY(flight_id) REFERENCES flights(flight_id)
            )
        """)
        count = con.execute("SELECT COUNT(*) FROM flights").fetchone()[0]
        if count == 0:
            sample_flights = [
                ("Air India", "Bengaluru", "Delhi", "2026-12-01 08:30", 5200, 60, 60),
                ("IndiGo", "Bengaluru", "Mumbai", "2026-12-01 11:15", 4100, 50, 50),
                ("Vistara", "Delhi", "Bengaluru", "2026-12-02 17:45", 6100, 45, 45),
                ("Air India", "Chennai", "Bengaluru", "2026-12-03 09:00", 3200, 40, 40),
            ]
            con.executemany("""
                INSERT INTO flights
                (airline, source, destination, departure, price, total_seats, available_seats)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, sample_flights)

def list_flights(source_city=None, destination_city=None):
    query = "SELECT * FROM flights WHERE available_seats > 0"
    params = []
    if source_city:
        query += " AND LOWER(source) = LOWER(?)"
        params.append(source_city.strip())
    if destination_city:
        query += " AND LOWER(destination) = LOWER(?)"
        params.append(destination_city.strip())
    query += " ORDER BY departure"
    with connect() as con:
        return con.execute(query, params).fetchall()

def book_ticket(flight_id, passenger_name, age, phone):
    name = passenger_name.strip()
    phone = phone.strip()
    if not name:
        raise ValueError("Passenger name cannot be empty.")
    if not isinstance(age, int) or age <= 0:
        raise ValueError("Age must be a positive whole number.")
    if not phone.isdigit() or len(phone) != 10:
        raise ValueError("Phone number must contain exactly 10 digits.")

    pnr = uuid.uuid4().hex[:8].upper()
    with connect() as con:
        flight = con.execute(
            "SELECT available_seats FROM flights WHERE flight_id = ?", (flight_id,)
        ).fetchone()
        if flight is None:
            raise ValueError("Flight does not exist.")
        if flight[0] <= 0:
            raise ValueError("No seats available.")
        con.execute(
            "UPDATE flights SET available_seats = available_seats - 1 WHERE flight_id = ?",
            (flight_id,)
        )
        con.execute("""
            INSERT INTO bookings
            (pnr, passenger_name, age, phone, flight_id, status)
            VALUES (?, ?, ?, ?, ?, 'CONFIRMED')
        """, (pnr, name, age, phone, flight_id))
    return pnr

def get_booking(pnr):
    with connect() as con:
        return con.execute("""
            SELECT b.pnr, b.passenger_name, b.age, b.phone, b.status,
                   f.airline, f.source, f.destination, f.departure, f.price
            FROM bookings b JOIN flights f ON b.flight_id = f.flight_id
            WHERE b.pnr = ?
        """, (pnr.strip().upper(),)).fetchone()

def cancel_booking(pnr):
    with connect() as con:
        booking = con.execute(
            "SELECT flight_id, status FROM bookings WHERE pnr = ?",
            (pnr.strip().upper(),)
        ).fetchone()
        if booking is None:
            raise ValueError("Booking not found.")
        if booking[1] == "CANCELLED":
            raise ValueError("Booking is already cancelled.")
        con.execute(
            "UPDATE bookings SET status = 'CANCELLED' WHERE pnr = ?",
            (pnr.strip().upper(),)
        )
        con.execute(
            "UPDATE flights SET available_seats = available_seats + 1 WHERE flight_id = ?",
            (booking[0],)
        )
    return True

def show_flights(flights):
    if not flights:
        print("No matching flights are currently available.")
        return
    print("\nID  AIRLINE       FROM         TO           DEPARTURE          PRICE   SEATS")
    print("-" * 82)
    for f in flights:
        print(f"{f[0]:<3} {f[1]:<13} {f[2]:<12} {f[3]:<12} {f[4]:<18} "
              f"Rs.{f[5]:<6.0f} {f[7]}")

def main():
    initialize_database()
    while True:
        print("\n====== FLIGHT RESERVATION SYSTEM ======")
        print("1. View all available flights")
        print("2. Search flights")
        print("3. Book a ticket")
        print("4. View booking")
        print("5. Cancel booking")
        print("6. Exit")
        choice = input("Enter choice: ").strip()

        try:
            if choice == "1":
                show_flights(list_flights())
            elif choice == "2":
                source_city = input("Enter source: ")
                destination_city = input("Enter destination: ")
                show_flights(list_flights(source_city, destination_city))
            elif choice == "3":
                show_flights(list_flights())
                flight_id = int(input("Enter flight ID: "))
                name = input("Passenger name: ")
                age = int(input("Passenger age: "))
                phone = input("10-digit phone number: ")
                pnr = book_ticket(flight_id, name, age, phone)
                print(f"Booking confirmed! Your PNR is: {pnr}")
            elif choice == "4":
                pnr = input("Enter PNR: ")
                booking = get_booking(pnr)
                if booking:
                    print("\nBOOKING DETAILS")
                    print("PNR:", booking[0], "| Passenger:", booking[1])
                    print("Status:", booking[4], "| Airline:", booking[5])
                    print("Route:", booking[6], "to", booking[7])
                    print("Departure:", booking[8], "| Fare: Rs.", booking[9])
                else:
                    print("Booking not found.")
            elif choice == "5":
                pnr = input("Enter PNR to cancel: ")
                cancel_booking(pnr)
                print("Booking cancelled successfully.")
            elif choice == "6":
                print("Thank you for using the Flight Reservation System.")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 6.")
        except ValueError as error:
            print("Error:", error)
        except Exception as error:
            print("Unexpected error:", error)

if __name__ == "__main__":
    main()
