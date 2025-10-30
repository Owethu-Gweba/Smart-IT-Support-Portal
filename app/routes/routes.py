from flask import Blueprint, render_template, request, redirect, url_for, jsonify, session, flash, current_app
import sqlite3
from datetime import datetime
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Message

bp = Blueprint('main', __name__)

@bp.app_template_filter("datetimeformat")
def datetimeformat(value, format="%B %d, %Y %H:%M"):
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S").strftime(format)
    except Exception:
        return value


@bp.route("/")
def home():
    return render_template("index.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        email = request.form["email"]
        role = "user"  

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
        conn.execute('PRAGMA journal_mode=WAL') 
        c = conn.cursor()

        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
            )
        """)

        try:
            c.execute("INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)",
                      (username, hashed_password, email, role))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists."
        conn.close()
        return redirect(url_for('main.login'))
    return render_template("register.html")


@bp.route("/login-ajax", methods=["POST"])
def login_ajax():
    data = request.get_json(force=True)
    username = data.get("username")
    password = data.get("password")

    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL')
    c = conn.cursor()
    c.execute("SELECT password, role FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    conn.close()

    if row and check_password_hash(row[0], password):
        session["username"] = username
        session["role"] = row[1]
        session["last_seen"] = datetime.now().isoformat()
        print("Session set for", username)
        return jsonify(success=True)
    print("Login failed for", username)
    return jsonify(success=False)


@bp.route("/check-login")
def check_login():
    return jsonify(logged_in="username" in session)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
        conn.execute('PRAGMA journal_mode=WAL')
        c = conn.cursor()
        c.execute("SELECT password, role FROM users WHERE username = ?", (username,))
        row = c.fetchone()
        conn.close()

        if row:
            stored_hash, role = row
            if check_password_hash(stored_hash, password):
                session["username"] = username
                session["role"] = role
                session["last_seen"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if role == "admin":
                    return redirect(url_for('main.admin_dashboard'))       
                return redirect(url_for('main.user_home'))      
        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"]

        conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
        conn.execute('PRAGMA journal_mode=WAL') 
        c = conn.cursor()
        c.execute("SELECT username FROM users WHERE email = ?", (email,))
        user = c.fetchone()

        if user:
            c.execute("DELETE FROM password_resets WHERE datetime(created_at) < datetime('now', '-1 hour')")

            reset_token = secrets.token_urlsafe(16)
            c.execute("INSERT INTO password_resets (email, token) VALUES (?, ?)", (email, reset_token))
            conn.commit()
            conn.close()

            from app import mail
            reset_link = url_for('main.reset_password', token=reset_token, _external=True)
            msg = Message("Password Reset Request",
                          sender="your_email@gmail.com",
                          recipients=[email])
            msg.body = f"Click the following link to reset your password:\n\n{reset_link}"
            mail.send(msg)

            flash("Password reset link sent to your email.", "success")
            return redirect(url_for('main.login'))
        else:
            flash("Email not found.", "danger")
            conn.close()
    return render_template("forgot_password.html")


@bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL') 
    c = conn.cursor()

    c.execute("""
        SELECT email FROM password_resets
        WHERE token = ? AND datetime(created_at) >= datetime('now', '-1 hour')
    """, (token,))
    user = c.fetchone()

    if not user:
        conn.close()
        flash("Invalid or expired token. Please request a new reset link.", "danger")
        return redirect(url_for('main.forgot_password'))

    if request.method == "POST":
        new_password = request.form["password"]
        hashed_pw = generate_password_hash(new_password)

        c.execute("UPDATE users SET password = ? WHERE email = ?", (hashed_pw, user[0]))
        c.execute("DELETE FROM password_resets WHERE token = ?", (token,))
        conn.commit()
        conn.close()

        flash("Password has been reset. You can now log in.", "success")
        return redirect(url_for('main.login'))

    conn.close()
    return render_template("reset_password.html", token=token)


@bp.route("/submit", methods=["POST"])
def submit_ticket():
    if "username" not in session:
        return jsonify({"error": "You must be logged in"}), 403

    data = request.get_json(force=True)
    name = data.get("name")
    email = data.get("email")
    issue = data.get("issue")

    if not all([name, email, issue]):
        return jsonify({"error": "Missing ticket data"}), 400

    try:
        conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
        conn.execute('PRAGMA journal_mode=WAL')
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                name TEXT,
                email TEXT,
                issue TEXT,
                status TEXT DEFAULT 'Open'
            )
        """)
        c.execute("INSERT INTO tickets (username, name, email, issue) VALUES (?, ?, ?, ?)",
                  (session["username"], name, email, issue))
        conn.commit()
    except Exception as e:
        print("Failed to insert ticket:", e)
        return jsonify({"error": "Database error: " + str(e)}), 500
    finally:
        conn.close()

    try:
        from app import mail
        msg = Message("New Support Ticket Submitted",
                      sender="sisp@gmail.com",
                      recipients=["admin@example.com"])
        msg.body = f"{name} submitted a ticket: {issue}"
        mail.send(msg)
    except Exception as mail_err:
        print("Mail error:", mail_err)

    return jsonify({"success": True, "redirect_url": url_for('main.my_tickets')})


@bp.route("/user")
def user_home():
    if "username" not in session:
        return redirect(url_for('main.login'))

    current_user = session["username"]

    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL')  
    c = conn.cursor()

    c.execute("""
        SELECT name, issue, submitted, status, solution
        FROM tickets
        WHERE username != ? AND status = 'Resolved'
        ORDER BY last_updated DESC
    """, (current_user,))
    tickets = c.fetchall()
    conn.close()

    return render_template("user_home.html", tickets=tickets)


@bp.route("/my_tickets")
def my_tickets():
    if "username" not in session:
        return redirect(url_for('main.home'))

    username = session["username"]
    conn = sqlite3.connect(current_app.config["DATABASE_PATH"])
    c = conn.cursor()
    c.execute("""
        SELECT id, issue, status, solution, submitted, last_updated 
        FROM tickets 
        WHERE username = ? 
        ORDER BY submitted DESC
    """, (username,))
    tickets = c.fetchall()
    conn.close()
    return render_template("my_tickets.html", tickets=tickets)


def get_db():
    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL') 
    conn.row_factory = sqlite3.Row
    return conn


@bp.route("/edit_ticket/<int:ticket_id>", methods=["POST"])
def edit_ticket(ticket_id):
    if "username" not in session:
        return jsonify({"error": "Not logged in"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON payload"}), 400

    new_issue = data.get("issue")
    if not new_issue:
        return jsonify({"error": "Issue cannot be empty"}), 400

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE tickets 
            SET issue = ?, last_updated = ? 
            WHERE id = ? AND username = ?
        """, (new_issue, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ticket_id, session["username"]))
        conn.commit()
        conn.close()

        if cur.rowcount == 0:
            return jsonify({"error": "Ticket not found or you do not have permission"}), 404

        return jsonify({"success": True})

    except Exception as e:
        print("Error updating ticket:", e)
        return jsonify({"error": "Server error occurred"}), 500


@bp.route("/close_ticket/<int:ticket_id>", methods=["POST"])
def close_ticket(ticket_id):
    if "username" not in session:
        return jsonify({"error": "Not logged in"}), 403

    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE tickets 
        SET status = 'Closed', last_updated = ? 
        WHERE id = ? AND name = ?
    """, (datetime.now(), ticket_id, session["username"]))
    conn.commit()
    conn.close()

    return jsonify({"success": True})


@bp.route("/admin", methods=["GET", "POST"])
def admin_dashboard():
    if "username" not in session or session.get("role") != "admin":
        return redirect(url_for('main.login'))
    
    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL')  
    cursor = conn.cursor()

    filter_status = request.form.get("status") if request.method == "POST" else None
    search_term = request.form.get("search") if request.method == "POST" else None

    query = "SELECT id, name, email, issue, status, solution, submitted, last_updated FROM tickets WHERE 1=1"
    params = []

    if filter_status and filter_status != "All":
        query += " AND status = ?"
        params.append(filter_status)

    if search_term:
        query += " AND (issue LIKE ? OR name LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])

    cursor.execute(query, params)
    tickets = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status = 'Open'")
    result = cursor.fetchone()
    new_ticket_count = int(result[0]) if result else 0

    conn.close()
    
    return render_template("Admin.html",
        tickets=tickets,
        new_ticket_count=new_ticket_count,
        issue_labels=[],  
        issue_counts=[])


@bp.route("/register_admin", methods=["GET", "POST"])
def register_admin():
    if "username" not in session or session.get("role") != "admin":
        return redirect(url_for('main.login'))

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
        conn.execute('PRAGMA journal_mode=WAL') 
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT)")
        try:
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, password, role))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists."
        conn.close()
        return redirect(url_for('main.admin_dashboard'))

    return render_template("register_admin.html", is_admin=session.get("role") == "admin")


@bp.route("/update_status/<int:ticket_id>", methods=["POST"])
def update_ticket_status(ticket_id):
    new_status = request.form.get("new_status")
    solution = request.form.get("solution", "").strip()
    
    if not new_status:
        return "Status is required", 400

    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    c = conn.cursor()
    try:
        c.execute("""
            UPDATE tickets 
            SET status = ?, solution = ?, last_updated = CURRENT_TIMESTAMP 
            WHERE id = ?
        """, (new_status, solution, ticket_id))
        conn.commit()
    except Exception as e:
        print("Error updating ticket:", e)
        return "Error updating ticket", 500
    finally:
        conn.close()

    return redirect(url_for('main.admin_dashboard'))


@bp.route("/notifications")
def notifications():
    if "username" not in session:
        return jsonify({"messages": [], "new_ticket_count": 0})

    username = session["username"]
    role = session.get("role", "user")
    last_seen = session.get("last_seen", "1970-01-01 00:00:00")

    conn = sqlite3.connect(current_app.config["DATABASE_PATH"], check_same_thread=False, timeout=10)
    conn.execute('PRAGMA journal_mode=WAL')
    c = conn.cursor()

    messages = []
    new_ticket_count = 0

    if role == "admin":
        c.execute("""
            SELECT name, issue, status, submitted
            FROM tickets
            WHERE submitted > ? OR last_updated > ?
        """, (last_seen, last_seen))
        updates = c.fetchall()

        for name, issue, status, submitted in updates:
            msg = f"Ticket from {name}: '{issue}' status is now '{status}'"
            messages.append(msg)

        c.execute("SELECT COUNT(*) FROM tickets WHERE submitted > ?", (last_seen,))
        new_ticket_count = c.fetchone()[0]

    else:
        c.execute("""
            SELECT issue, status
            FROM tickets
            WHERE name = ? AND last_updated > ?
        """, (username, last_seen))
        updates = c.fetchall()

        messages = [f"Your ticket '{issue}' status is now '{status}'" for issue, status in updates]

    conn.close()
    session["last_seen"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return jsonify({
        "messages": messages,
        "new_ticket_count": new_ticket_count
    })


@bp.route("/navbar-refresh")
def navbar_refresh():
    return render_template("navbar.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('main.home'))