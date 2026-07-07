import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS event_media(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    event_id INTEGER,

    media_id INTEGER,

    FOREIGN KEY(event_id)
    REFERENCES event(event_id),

    FOREIGN KEY(media_id)
    REFERENCES media(media_id)

)
""")

conn.commit()
conn.close()

print("Event Media Table Created Successfully!")