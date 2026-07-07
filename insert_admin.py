import sqlite3

conn = sqlite3.connect('database/cinema_pr.db')
cursor = conn.cursor()

cursor.execute("""
INSERT INTO users
(name,email,password,role)

VALUES
(
'Admin',
'admin@gmail.com',
'admin123',
'admin'
)
""")

conn.commit()
conn.close()

print("Admin Added Successfully!")