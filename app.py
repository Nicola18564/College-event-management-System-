
import os
import time
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "college-event-demo-key")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root123"),
    "database": os.getenv("DB_NAME", "college_events")
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def initialize_database():
    for attempt in range(30):
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    description TEXT,
                    event_date DATE NOT NULL,
                    venue VARCHAR(150) NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS registrations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_name VARCHAR(100) NOT NULL,
                    email VARCHAR(150) NOT NULL,
                    usn VARCHAR(30) NOT NULL,
                    event_id INT NOT NULL,
                    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_registration (email, event_id),
                    FOREIGN KEY (event_id) REFERENCES events(id)
                )
            """)

            cursor.execute("SELECT COUNT(*) FROM events")
            count = cursor.fetchone()[0]

            if count == 0:
                sample_events = [
                    ("Tech Fest 2026", "Technical competitions and exhibitions",
                     "2026-12-20", "Main Auditorium"),
                    ("Cultural Fest 2026", "Music, dance and cultural activities",
                     "2026-12-22", "College Ground"),
                    ("Hackathon 2026", "24-hour coding competition",
                     "2026-12-25", "Computer Lab")
                ]

                cursor.executemany("""
                    INSERT INTO events
                    (name, description, event_date, venue)
                    VALUES (%s, %s, %s, %s)
                """, sample_events)

            conn.commit()
            cursor.close()
            conn.close()

            print("Database initialized successfully!")
            return

        except Error as error:
            print(f"Database connection attempt {attempt + 1}: {error}")
            time.sleep(2)

    raise RuntimeError("Could not connect to MySQL database")


@app.route("/")
def home():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM events ORDER BY event_date")
    events = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("index.html", events=events)


@app.route("/register/<int:event_id>", methods=["GET", "POST"])
def register(event_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM events WHERE id = %s", (event_id,))
    event = cursor.fetchone()

    if not event:
        cursor.close()
        conn.close()
        return "Event not found", 404

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        usn = request.form.get("usn", "").strip()

        if not name or not email or not usn or len(name) > 100:
            flash("Please enter valid registration details.", "error")
        else:
            try:
                cursor.execute("""
                    INSERT INTO registrations
                    (student_name, email, usn, event_id)
                    VALUES (%s, %s, %s, %s)
                """, (name, email, usn, event_id))

                conn.commit()
                flash("Registration successful!", "success")
                cursor.close()
                conn.close()
                return redirect(url_for("home"))

            except Error as error:
                conn.rollback()
                if error.errno == 1062:
                    flash("You have already registered for this event.", "error")
                else:
                    flash("Registration failed. Please try again.", "error")

    cursor.close()
    conn.close()

    return render_template("register.html", event=event)


@app.route("/participants")
def participants():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.student_name, r.email, r.usn,
               e.name AS event_name, r.registered_at
        FROM registrations r
        JOIN events e ON r.event_id = e.id
        ORDER BY r.registered_at DESC
    """)

    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("participants.html", records=records)


@app.route("/health")
def health():
    try:
        conn = get_connection()
        conn.close()
        return {"status": "healthy", "database": "connected"}, 200
    except Error:
        return {"status": "unhealthy", "database": "disconnected"}, 503


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000, debug=False)
else:
    # Initialize database when the production server imports this module.
    initialize_database()
