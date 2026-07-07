import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')

cursor = conn.cursor()

cursor.execute("SELECT * FROM campaign")

rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()