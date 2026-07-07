import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS influencer(

    influencer_id INTEGER PRIMARY KEY AUTOINCREMENT,

    influencer_name TEXT,
    platform TEXT,
    followers INTEGER,
    email TEXT,
    status TEXT

)
""")

conn.commit()
conn.close()

print("Influencer Table Created Successfully!")