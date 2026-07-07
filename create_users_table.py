import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(

    user_id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    email TEXT UNIQUE,

    password TEXT,

    role TEXT

)
""")

conn.commit()
conn.close()

print("Users Table Created Successfully!")