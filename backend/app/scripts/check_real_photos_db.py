import sqlite3

conn = sqlite3.connect("civicai.db")
c = conn.cursor()

c.execute("""
    SELECT c.id, c.complaint_number, c.title, m.file_url 
    FROM complaints c 
    LEFT JOIN complaint_media m ON c.id = m.complaint_id 
    ORDER BY c.id DESC
""")
rows = c.fetchall()
print(f"Total complaints in DB: {len(rows)}")
for r in rows:
    has_photo = "REAL PHOTO: " + r[3][:45] if r[3] else "EMPTY (No photo)"
    print(f"- {r[1]} | {r[2][:35]}... | {has_photo}")

conn.close()

