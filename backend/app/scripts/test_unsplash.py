import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = {
    "Potholes": "https://images.unsplash.com/photo-1515162816999-a0c47dc192f7?w=640&auto=format&fit=crop&q=80",
    "Broken streetlights": "https://images.unsplash.com/photo-1509114397022-ed747cca3f65?w=640&auto=format&fit=crop&q=80",
    "Garbage": "https://images.unsplash.com/photo-1605600659908-0ef719419d41?w=640&auto=format&fit=crop&q=80",
    "Water leakage": "https://images.unsplash.com/photo-1585829365295-ab7cd400c167?w=640&auto=format&fit=crop&q=80",
    "Fallen trees": "https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=640&auto=format&fit=crop&q=80",
    "Drainage blockage": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=640&auto=format&fit=crop&q=80"
}

for cat, url in urls.items():
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            print(f"{cat}: HTTP {r.status} (Length: {len(r.read())} bytes)")
    except Exception as e:
        print(f"{cat} FAILED: {e}")

