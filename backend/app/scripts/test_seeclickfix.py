import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Test SeeClickFix public API which provides real citizen reports with REAL citizen uploaded photos
url = "https://seeclickfix.com/api/v2/issues?per_page=10"
req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=8) as r:
        data = json.loads(r.read().decode())
        issues = data.get("issues", [])
        print(f"Fetched {len(issues)} SeeClickFix issues:")
        with_media = 0
        for it in issues:
            media = it.get("media", {})
            img_url = media.get("image_full") or media.get("image_square_100x100")
            print(f"- #{it.get('id')}: {it.get('summary')} | Status: {it.get('status')} | Photo: {img_url}")
            if img_url:
                with_media += 1
        print(f"Total with real citizen photos: {with_media}/{len(issues)}")
except Exception as e:
    print("Error querying SeeClickFix:", e)

