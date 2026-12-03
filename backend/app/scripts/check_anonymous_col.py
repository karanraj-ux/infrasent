import sqlite3

conn = sqlite3.connect("civicai.db")
c = conn.cursor()

try:
    c.execute("ALTER TABLE complaints ADD COLUMN is_anonymous BOOLEAN DEFAULT 0")
    print("Added is_anonymous column to complaints table.")
except Exception as e:
    print("Column is_anonymous already exists or:", e)

# Test select
c.execute("SELECT id, complaint_number, is_anonymous FROM complaints LIMIT 3")
print("Complaints sample:", c.fetchall())

conn.commit()
conn.close()

