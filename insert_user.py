import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

password = generate_password_hash("1234")

cursor.execute(
    "INSERT INTO users (email, password, role) VALUES (?, ?, ?)",
    ("admin@gmail.com", password, "admin")
)

conn.commit()
conn.close()

print("Admin created successfully ✅")