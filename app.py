from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)

# ======================
# DATABASE CONFIGURATION
# ======================
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pizza_restaurant.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ======================
# DATABASE MODELS
# ======================
class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    time = db.Column(db.String(50), nullable=False)
    guests = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())


class ContactMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)/
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), server_default=func.now())


# ======================
# EMAIL SETTINGS
# ======================
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_ADDRESS = "yourgmail@gmail.com"
EMAIL_PASSWORD = "yourapppassword"


def send_email(subject, body, to_email):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email

    try:
        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print("Email failed:", e)
        return False


# ======================
# PAGE ROUTES (HTML PAGES)
# ======================

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/menu")
def menu():
    return render_template("menu.html")


@app.route("/locations")
def locations():
    return render_template("location.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/reservations")
def reservation_page():
    return render_template("reservations.html")


# ======================
# API ENDPOINTS (for forms)
# ======================

@app.route("/reserve", methods=["POST"])
def reserve_table():
    data = request.json

    new_reservation = Reservation(
        name=data["name"],
        email=data["email"],
        phone=data["phone"],
        date=data["date"],
        time=data["time"],
        guests=data["guests"]
    )

    db.session.add(new_reservation)
    db.session.commit()

    send_email(
        "New Table Reservation",
        f"New reservation:\n\n"
        f"Name: {data['name']}\n"
        f"Email: {data['email']}\n"
        f"Phone: {data['phone']}\n"
        f"Date: {data['date']}\n"
        f"Time: {data['time']}\n"
        f"Guests: {data['guests']}",
        EMAIL_ADDRESS
    )

    return jsonify({"message": "Reservation successful"}), 201


@app.route("/contact_form", methods=["POST"])
def contact_form():
    data = request.json

    new_message = ContactMessage(
        name=data["name"],
        email=data["email"],
        message=data["message"]
    )

    db.session.add(new_message)
    db.session.commit()

    send_email(
        "New Contact Message",
        f"Message from {data['name']} ({data['email']}):\n\n{data['message']}",
        EMAIL_ADDRESS
    )

    return jsonify({"message": "Message sent successfully"}), 201


# ======================
# INITIALIZE THE DATABASE
# ======================
def init_db():
    with app.app_context():
        db.create_all()


# ======================
# RUN SERVER
# ======================
if __name__ == "__main__":
    init_db()
    app.run(debug=True)