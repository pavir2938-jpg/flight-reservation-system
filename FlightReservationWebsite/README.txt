FLIGHT RESERVATION SYSTEM - WEB VERSION

This project adds a browser-based interface to the existing Python + SQLite flight reservation logic.

FEATURES
- View all available flights
- Search by source and destination
- Book a ticket with passenger name, age and 10-digit phone number
- Generate and display a PNR
- Retrieve booking details using PNR
- Cancel a confirmed booking and restore one available seat

TECHNOLOGIES
- Frontend: HTML, CSS, Jinja templates
- Backend: Python Flask
- Database: SQLite

HOW TO RUN ON WINDOWS 11
1. Extract FlightReservationWebsite.zip.
2. Open the extracted FlightReservationWebsite folder.
3. Click the File Explorer address bar, type cmd and press Enter.
4. (Recommended) Create a virtual environment:
      python -m venv venv
      venv\Scripts\activate
5. Install Flask:
      python -m pip install -r requirements.txt
6. Start the website:
      python app.py
7. Open this address in Chrome or Edge:
      http://127.0.0.1:5000

IMPORTANT
- Keep app.py and flight_reservation.py in the same folder.
- The SQLite database file is created automatically in this folder.
- This is a local academic demo. It is not deployed publicly and does not include login, payment processing, email or live airline inventory.
- For a real deployment, change the Flask secret key, disable debug mode, add authentication and use production security settings.
- Sample flight data is preloaded by the original project. Existing database records are retained if the database already exists.
