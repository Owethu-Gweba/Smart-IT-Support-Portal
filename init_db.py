# init_db.py
import os
import sqlite3
from werkzeug.security import generate_password_hash
from config import Config

# ---------- Paths ----------
SQL_FILE_PATH = os.path.join(os.path.dirname(__file__), "ticket_db_init.sql")
DB_DIR = os.path.dirname(Config.DATABASE_PATH)

# ---------- Ensure instance/ folder exists ----------
os.makedirs(DB_DIR, exist_ok=True)

# ---------- Read SQL schema ----------
try:
    with open(SQL_FILE_PATH, "r", encoding="utf-8") as f:
        sql_schema = f.read()
except FileNotFoundError:
    raise FileNotFoundError(
        f"Could not find {SQL_FILE_PATH}. Make sure the SQL script is in the project folder."
    )

# ---------- Connect to database ----------
conn = sqlite3.connect(Config.DATABASE_PATH)
cursor = conn.cursor()

# ---------- Execute schema ----------
cursor.executescript(sql_schema)
print("Database schema applied from ticket_db_init.sql")

# ---------- Insert default admin ----------
admin_username = "admin"
admin_password = generate_password_hash("admin123")
admin_role = "admin"

try:
    cursor.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        (admin_username, admin_password, admin_role)
    )
    print("Default admin created → username='admin'  password='admin123'")
except sqlite3.IntegrityError:
    print("Admin user already exists – skipping insert.")

# ---------- Finish ----------
conn.commit()
conn.close()
print("Database initialized successfully.")
