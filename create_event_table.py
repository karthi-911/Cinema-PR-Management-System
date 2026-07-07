import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS event (

    event_id INTEGER PRIMARY KEY AUTOINCREMENT,

    campaign_id INTEGER,

    event_name TEXT,
    event_type TEXT,
    venue TEXT,
    event_date TEXT,
    status TEXT,

    FOREIGN KEY (campaign_id)
    REFERENCES campaign(campaign_id)

)
""")

conn.commit()
conn.close()

print("Event Table Created Successfully!")