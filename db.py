import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS campaign (

    campaign_id INTEGER PRIMARY KEY AUTOINCREMENT,

    movie_name TEXT,
    production_house TEXT,
    genre TEXT,
    release_date TEXT,
    budget REAL

)
''')

conn.commit()

conn.close()

print("Campaign Table Created Successfully!")