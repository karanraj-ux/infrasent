import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Test SF 311 / Boston 311 Open311 endpoints
url = "https://mobile311.sfgov.org/open311/v2/requests.json"
req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=8) as r:
        data = json.loads(r.read().decode())
        print(f"Open311 SF returned {len(data)} requests:")
        with_photos = 0
        for item in data[:10]:
            media_url = item.get("media_url")
            print(f"- #{item.get('service_request_id')}: {item.get('service_name')} | Status: {item.get('status')} | Media: {media_url}")
            if media_url:
                with_photos += 1
        print(f"Total with real photos: {with_photos}")
except Exception as e:
    print("Error querying SF Open311:", e)

