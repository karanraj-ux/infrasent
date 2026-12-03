import sqlite3

conn = sqlite3.connect(r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\backend\civicai.db")
cur = conn.cursor()

# Update ticket #23 (Damaged public property reported at 98 Crestlake Dr) to real Bengaluru road crater
cur.execute("""
    UPDATE complaints 
    SET title = 'Lethal Asphalt Crater on Arterial Transit Lane',
        category = 'Potholes',
        address = 'Outer Ring Road - Hoskote Junction, Bengaluru',
        landmark = 'Near Hoskote Flyover Approach',
        nearest_landmark = 'Adjacent to Metro Pillar 184',
        municipal_ward = 'Ward 104 - Hoskote Transit Corridor',
        description = 'Critical 45cm deep utility trench crater left open after BWSSB pipe repair. Causes severe vehicular swerving and two-wheeler skids.'
    WHERE id = 23 OR title LIKE '%98 Crestlake%'
""")

conn.commit()
print("Updated rows:", cur.rowcount)

cur.execute("SELECT id, complaint_number, title, category, address FROM complaints WHERE id = 23 OR title LIKE '%Asphalt%' LIMIT 5")
for r in cur.fetchall():
    print(r)

conn.close()
