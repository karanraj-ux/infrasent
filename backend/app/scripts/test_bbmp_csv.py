import urllib.request
import csv
import io
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://data.opencity.in/dataset/54344a76-a37a-4d05-961c-df9bac5494ad/resource/58808356-4b0a-4b02-9d70-75993b4dcd1c/download/413fa9ec-8d06-4ecb-884e-1436c5a0f5dd.csv"
req = urllib.request.Request(url, headers={"User-Agent": "CivicAI/1.0"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=15) as r:
        lines = [r.readline().decode('utf-8', errors='ignore') for _ in range(15)]
        reader = csv.reader(io.StringIO("".join(lines)))
        header = next(reader)
        print("Header columns:", header)
        for i, row in enumerate(reader):
            print(f"Row {i+1}:", dict(zip(header, row)))
except Exception as e:
    print("Error reading BBMP CSV:", e)

