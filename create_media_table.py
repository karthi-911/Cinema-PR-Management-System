import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS media(

    media_id INTEGER PRIMARY KEY AUTOINCREMENT,

    media_name TEXT,
    channel_type TEXT,
    audience_reach INTEGER,
    email TEXT,
    status TEXT

)
""")

conn.commit()
conn.close()

print("Media Table Created Successfully!")