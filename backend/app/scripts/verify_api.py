import urllib.request
import json

req = urllib.request.Request("http://localhost:8000/api/complaints", headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, timeout=5) as r:
        data = json.loads(r.read().decode())
        print(f"API successfully returned {len(data)} complaints:")
        for item in data[:6]:
            print(f"- {item.get('complaint_number')} | {item.get('category')} | {item.get('municipal_ward')} | Status: {item.get('status')}")
except Exception as e:
    print("API query error:", e)

