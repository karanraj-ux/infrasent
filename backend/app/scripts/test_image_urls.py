import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = [
    "https://upload.wikimedia.org/wikipedia/commons/thumb/3/35/Pothole_on_road.jpg/640px-Pothole_on_road.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d9/Fallen_tree_blocking_road.jpg/640px-Fallen_tree_blocking_road.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/Damaged_street_lamp_post.jpg/640px-Damaged_street_lamp_post.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Overflowing_garbage_dumpster.jpg/640px-Overflowing_garbage_dumpster.jpg"
]

for u in urls:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "CivicAI/1.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=5) as r:
            print(f"URL: {u[:60]}... -> Status {r.status}")
    except Exception as e:
        print(f"FAILED: {u[:60]}... -> Error: {e}")

