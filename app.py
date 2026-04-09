from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"


# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("home.html")


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user"] = user[1]
            session["role"] = user[3]

            flash("Login successful ✅", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid Credentials ❌", "danger")

    return render_template("login.html")


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html", user=session["user"], role=session["role"])


# ---------- CREATE REQUEST ----------
@app.route("/create", methods=["GET", "POST"])
def create():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        category = request.form.get("category")
        priority = request.form.get("priority")

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO requests (user_email, title, description, category, priority, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (session["user"], title, description, category, priority, "Pending"))

        conn.commit()
        conn.close()

        flash("Request Created ✅", "success")
        return redirect(url_for("view_requests"))

    return render_template("create_request.html")


# ---------- VIEW REQUESTS ----------
@app.route("/requests")
def view_requests():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests WHERE user_email=?", (session["user"],))
    data = cursor.fetchall()

    conn.close()

    return render_template("view_requests.html", data=data)


# ---------- ADMIN PANEL ----------
@app.route("/admin")
def admin():
    if "user" not in session or session["role"] != "admin":
        return "Access Denied ❌"

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM requests")
    data = cursor.fetchall()

    conn.close()

    return render_template("admin.html", data=data)


# ---------- UPDATE STATUS ----------
@app.route("/update/<int:id>/<status>")
def update(id, status):
    if "user" not in session or session["role"] != "admin":
        return "Access Denied ❌"

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("UPDATE requests SET status=? WHERE id=?", (status, id))

    conn.commit()
    conn.close()

    flash("Status Updated ✅", "info")
    return redirect(url_for("admin"))


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run()