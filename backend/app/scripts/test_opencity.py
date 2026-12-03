import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://data.opencity.in/api/3/action/package_search?q=grievances"
req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
        data = json.loads(r.read().decode())
        results = data.get("result", {}).get("results", [])
        print(f"OpenCity returned {len(results)} packages:")
        for pkg in results[:3]:
            print(f"- Title: {pkg.get('title')}")
            for res in pkg.get("resources", [])[:2]:
                print(f"    Resource: {res.get('name')} | Format: {res.get('format')} | URL: {res.get('url')}")
except Exception as e:
    print("Error querying OpenCity:", e)

