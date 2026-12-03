import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://data.cityofnewyork.us/resource/erm2-nwe9.json?$limit=10&$order=created_date%20DESC"
req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
        data = json.loads(r.read().decode())
        print(f"Successfully fetched {len(data)} real complaints:")
        for item in data[:5]:
            print(f"- {item.get('complaint_type')} | {item.get('descriptor')} | {item.get('incident_address')} | Status: {item.get('status')}")
except Exception as e:
    print("Fetch error:", e)

