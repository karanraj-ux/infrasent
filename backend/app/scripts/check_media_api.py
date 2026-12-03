import urllib.request
import json

req = urllib.request.Request("http://localhost:8000/api/complaints", headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, timeout=5) as r:
        data = json.loads(r.read().decode())
        print(f"Total: {len(data)}")
        for item in data[:3]:
            print("ID:", item.get("complaint_number"))
            print("Media:", item.get("media"))
            print("Completion photo:", item.get("completion_photo_url"))
except Exception as e:
    print("Error:", e)

