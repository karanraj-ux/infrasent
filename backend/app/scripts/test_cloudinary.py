import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://spot-sf-res.cloudinary.com/image/upload/v1792871953/puefwyek4wmzhdi5m2yf.jpg"
req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=8) as r:
        print(f"Cloudinary image returned HTTP {r.status} (Length: {len(r.read())} bytes)")
except Exception as e:
    print("Error:", e)

