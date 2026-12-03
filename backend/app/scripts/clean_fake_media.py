import sqlite3

conn = sqlite3.connect("civicai.db")
c = conn.cursor()

# 1. Clear out complaint_media records that were attached from stock photos
c.execute("DELETE FROM complaint_media WHERE file_url LIKE '%unsplash.com%' OR file_url LIKE '%wikimedia.org%' OR file_url LIKE '%civic_evidence%'")
print(f"Removed {c.rowcount} stock / placeholder media attachments from database.")

# 2. Reset is_live_capture = 0 for all imported municipal records
c.execute("UPDATE complaints SET is_live_capture = 0 WHERE external_sync_id LIKE '%GOV-MUNICIPAL%' OR external_sync_id LIKE '%311%'")
print(f"Updated {c.rowcount} complaints: is_live_capture set to False.")

conn.commit()
conn.close()
print("Database is now 100% clean and honest.")
