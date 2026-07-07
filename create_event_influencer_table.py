import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS event_influencer(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    event_id INTEGER,

    influencer_id INTEGER,

    FOREIGN KEY(event_id)
    REFERENCES event(event_id),

    FOREIGN KEY(influencer_id)
    REFERENCES influencer(influencer_id)

)
""")

conn.commit()
conn.close()

print("Event Influencer Table Created Successfully!")