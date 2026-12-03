from flask import Flask, render_template, request, redirect, url_for, flash
import flight_reservation as core

app = Flask(__name__)
app.secret_key = "change-this-for-a-real-deployment"

core.initialize_database()

@app.route("/")
def home():
    source = request.args.get("source", "").strip()
    destination = request.args.get("destination", "").strip()
    flights = core.list_flights(source or None, destination or None)
    return render_template("index.html", flights=flights, source=source, destination=destination)

@app.route("/book/<int:flight_id>", methods=["GET", "POST"])
def book(flight_id):
    flight = next((f for f in core.list_flights() if f[0] == flight_id), None)
    if flight is None:
        flash("This flight is unavailable or has no seats left.", "error")
        return redirect(url_for("home"))
    if request.method == "POST":
        try:
            name = request.form.get("name", "")
            age = int(request.form.get("age", "0"))
            phone = request.form.get("phone", "")
            pnr = core.book_ticket(flight_id, name, age, phone)
            return redirect(url_for("booking", pnr=pnr))
        except (ValueError, TypeError) as exc:
            flash(str(exc), "error")
    return render_template("book.html", flight=flight)

@app.route("/booking", methods=["GET", "POST"])
def find_booking():
    if request.method == "POST":
        return redirect(url_for("booking", pnr=request.form.get("pnr", "").strip()))
    return render_template("find_booking.html")

@app.route("/booking/<pnr>")
def booking(pnr):
    details = core.get_booking(pnr)
    if not details:
        flash("No booking was found for that PNR.", "error")
        return redirect(url_for("find_booking"))
    return render_template("booking.html", booking=details)

@app.route("/cancel/<pnr>", methods=["POST"])
def cancel(pnr):
    try:
        core.cancel_booking(pnr)
        flash("Booking cancelled. The seat has been released.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("booking", pnr=pnr))

if __name__ == "__main__":
    app.run(debug=True)
