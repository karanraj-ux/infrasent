import sqlite3

conn = sqlite3.connect("civicai.db")
c = conn.cursor()

# 1. Update is_live_capture = 0 for all imported records
c.execute("UPDATE complaints SET is_live_capture = 0 WHERE external_sync_id LIKE '%GOV-MUNICIPAL%' OR external_sync_id LIKE '%311%'")
print("Reset is_live_capture to False for all imported municipal registry records.")

# 2. Check complaints
c.execute("SELECT id, complaint_number, title, is_live_capture FROM complaints LIMIT 5")
rows = c.fetchall()
for r in rows:
    print(r)

conn.commit()
conn.close()
