# create_report_table.py

import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS report(

    report_id INTEGER PRIMARY KEY AUTOINCREMENT,

    event_id INTEGER,

    contributor_name TEXT,

    contributor_type TEXT,

    report_summary TEXT,

    report_link TEXT

)
""")

conn.commit()
conn.close()

print("Report Table Created Successfully!")