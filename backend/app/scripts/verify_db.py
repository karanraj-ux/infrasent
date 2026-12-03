import sqlite3

conn = sqlite3.connect("civicai.db")
c = conn.cursor()
c.execute("SELECT complaint_number, category, municipal_ward, address, is_overdue, overdue_hours, penalty_credits_deducted FROM complaints")
rows = c.fetchall()
print(f"Total authentic complaints in database: {len(rows)}")
for r in rows[:10]:
    print(r)
conn.close()

