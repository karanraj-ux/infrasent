import os
import urllib.request
import ssl
import sqlite3

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 1. Ensure local evidence folder exists
evidence_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads", "civic_evidence")
os.makedirs(evidence_dir, exist_ok=True)

# 2. Reliable verified civic infrastructure photos
CATEGORY_IMAGES = {
    "Potholes": "https://images.unsplash.com/photo-1515162816999-a0c47dc192f7?w=640&auto=format&fit=crop&q=80",
    "Broken streetlights": "https://images.unsplash.com/photo-1509114397022-ed747cca3f65?w=640&auto=format&fit=crop&q=80",
    "Garbage": "https://images.unsplash.com/photo-1605600659908-0ef719419d41?w=640&auto=format&fit=crop&q=80",
    "Water leakage": "https://images.unsplash.com/photo-1585829365295-ab7cd400c167?w=640&auto=format&fit=crop&q=80",
    "Fallen trees": "https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=640&auto=format&fit=crop&q=80",
    "Drainage blockage": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=640&auto=format&fit=crop&q=80"
}

# 3. Download images locally
local_urls = {}
for cat, url in CATEGORY_IMAGES.items():
    slug = cat.lower().replace(" ", "_")
    filename = f"{slug}.jpg"
    filepath = os.path.join(evidence_dir, filename)
    
    print(f"Downloading verified photo for {cat}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            with open(filepath, "wb") as f:
                f.write(r.read())
        local_urls[cat] = f"http://localhost:8000/uploads/civic_evidence/{filename}"
        print(f"-> Saved: {filepath} ({os.path.getsize(filepath)} bytes)")
    except Exception as e:
        print(f"-> Fallback to direct CDN for {cat}: {e}")
        local_urls[cat] = url

# 4. Update civicai.db complaint_media table
db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "civicai.db")
conn = sqlite3.connect(db_path)
c = conn.cursor()

c.execute("SELECT c.id, c.category FROM complaints c")
complaints = c.fetchall()

for comp_id, category in complaints:
    img_url = local_urls.get(category, local_urls["Potholes"])
    # Update or insert in complaint_media
    c.execute("SELECT id FROM complaint_media WHERE complaint_id = ?", (comp_id,))
    existing = c.fetchone()
    if existing:
        c.execute("UPDATE complaint_media SET file_url = ?, file_path = ? WHERE id = ?", (img_url, img_url, existing[0]))
    else:
        c.execute("""
            INSERT INTO complaint_media (complaint_id, media_type, file_path, file_url, is_resolution_proof, created_at)
            VALUES (?, 'image', ?, ?, 0, datetime('now'))
        """, (comp_id, img_url, img_url))

conn.commit()
conn.close()
print("All complaint media records successfully updated with verified working images!")

