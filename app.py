
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "stylesphere-local-dev-key")

# DATABASE
DATABASE = os.path.join(os.path.dirname(__file__), "users.db")


def get_db():
    return sqlite3.connect(DATABASE)


# CREATE DATABASE TABLE
def create_table():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()
# ORDERS TABLE
def create_orders_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            fullname TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

create_orders_table()
# ADD PAYMENT DETAILS COLUMNS
def add_payment_columns():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(orders)")
    columns = [column[1] for column in cursor.fetchall()]

    if "payment_status" not in columns:
        cursor.execute(
            "ALTER TABLE orders ADD COLUMN payment_status TEXT DEFAULT 'Pending'"
        )

    if "transaction_id" not in columns:
        cursor.execute(
            "ALTER TABLE orders ADD COLUMN transaction_id TEXT"
        )

    conn.commit()
    conn.close()

add_payment_columns()

# HOME PAGE
@app.route("/")
def home():
    
    return render_template("index.html")


# WOMEN PAGE
@app.route("/women")
def women():
    return render_template("women/women.html")


# WESTERN WEAR
@app.route("/western")
def western():
    return render_template("women/western.html")


# ETHNIC WEAR
@app.route("/ethnic")
def ethnic():
    return render_template("women/ethnic.html")


# KURTIS
@app.route("/kurtis")
def kurtis():
    return render_template("women/kurtis.html")


# DRESSES
@app.route("/dresses")
def dresses():
    return render_template("women/dresses.html")
# MEN'S COLLECTION
@app.route("/men")
def men():
    return render_template("men/men.html")


# CASUAL WEAR
@app.route("/casual")
def casual():
    return render_template("men/casual.html")


# FORMAL WEAR
@app.route("/formal")
def formal():
    return render_template("men/formal.html")


# MEN'S ETHNIC WEAR
@app.route("/men-ethnic")
def men_ethnic():
    return render_template("men/men_ethnic.html")
# KIDS COLLECTION
@app.route("/kids")
def kids():
    return render_template("kids/kids.html")


# GIRLS COLLECTION
@app.route("/girls")
def girls():
    return render_template("kids/girls.html")


# BOYS COLLECTION
@app.route("/boys")
def boys():
    return render_template("kids/boys.html")
# WISHLIST PAGE
@app.route("/wishlist")
def wishlist():
    return render_template("Wishlist.html")


# CART PAGE
@app.route("/cart")
def cart():
    return render_template("Cart.html")

# CHECKOUT PAGE
@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]
        payment_method = request.form["payment_method"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO orders
            (user_id, fullname, email, phone, address,
             payment_method, payment_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session.get("user_id"),
            fullname,
            email,
            phone,
            address,
            payment_method,
            "Pending"
        ))

        order_id = cursor.lastrowid
        conn.commit()
        conn.close()

        if payment_method == "Online Payment":
            session["pending_order_id"] = order_id
            return redirect(url_for("demo_payment"))

        return render_template(
            "order_success.html",
            order_id=order_id
        )

    # FETCH LOGGED-IN USER DETAILS
    conn = get_db()
    user = None

    if session.get("user_id"):
        user = conn.execute(
            "SELECT fullname, email FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

    conn.close()

    return render_template("checkout.html", user=user)

    # FETCH LOGGED-IN USER DETAILS
    conn = get_db()
    user = None

    if session.get("user_id"):
        user = conn.execute(
            "SELECT fullname, email FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

    conn.close()

    return render_template("checkout.html", user=user)
    
# REGISTRATION PAGE
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"].strip()
        email = request.form["email"].strip().lower()
        username = request.form["username"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match!")
            return redirect(url_for("register"))

        conn = get_db()
        cursor = conn.cursor()

        try:
            hashed_password = generate_password_hash(password)

            cursor.execute("""
                INSERT INTO users (fullname, email, username, password)
                VALUES (?, ?, ?, ?)
            """, (fullname, email, username, hashed_password))

            conn.commit()
            conn.close()

            flash("Registration successful! Please login.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            conn.close()
            flash("Email or Username already exists!")
            return redirect(url_for("register"))
    return render_template("register.html")


# LOGIN PAGE
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user[4], password):

            session["user_id"] = user[0]
            session["fullname"] = user[1]
            session["username"] = user[3]

            flash("Login successful!")
            return redirect(url_for("home"))

        else:
            flash("Invalid Username or Password!")
            return redirect(url_for("login"))

    return render_template("login.html")
# LOGOUT PAGE
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully!")
    return redirect(url_for("home"))
# DEMO PAYMENT PAGE
@app.route("/demo_payment")
def demo_payment():

    if not session.get("pending_order_id"):
        return redirect(url_for("checkout"))

    return render_template(
        "demo_payment.html",
        order_id=session["pending_order_id"]
    )
# COMPLETE DEMO PAYMENT
@app.route("/complete_payment", methods=["POST"])
def complete_payment():

    order_id = session.get("pending_order_id")

    if not order_id:
        return redirect(url_for("checkout"))

    transaction_id = "SSDEMO" + str(order_id)

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE orders
        SET payment_status = ?, transaction_id = ?
        WHERE order_id = ?
    """, ("Paid (Demo)", transaction_id, order_id))

    conn.commit()
    conn.close()

    session.pop("pending_order_id", None)

    return render_template(
        "order_success.html",
        order_id=order_id,
        payment_status="Paid (Demo)",
        transaction_id=transaction_id
    )
# MY ORDERS
@app.route("/my_orders")
def my_orders():

    if not session.get("user_id"):
        return redirect(url_for("login"))

    conn = get_db()

    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM orders
        WHERE user_id = ?
        ORDER BY order_id DESC
    """, (session["user_id"],))

    orders = cursor.fetchall()
    conn.close()

    return render_template("my_orders.html", orders=orders)

if __name__ == "__main__":
    app.run(debug=True)