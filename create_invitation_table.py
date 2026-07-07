import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS invitation(

    invitation_id INTEGER PRIMARY KEY AUTOINCREMENT,

    event_id INTEGER,

    recipient_name TEXT,

    recipient_type TEXT,

    invitation_status TEXT

)
""")

conn.commit()
conn.close()

print("Invitation Table Created Successfully!")