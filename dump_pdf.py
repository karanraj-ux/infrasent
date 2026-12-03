import pypdf

reader = pypdf.PdfReader(r"C:\Users\kr378\Downloads\NitroXSpark_SmartMobility.pdf")
print("Total pages in PDF:", len(reader.pages))

for idx, page in enumerate(reader.pages):
    print(f"\n==================== SLIDE {idx+1} ====================")
    text = page.extract_text()
    if text:
        print(text.strip())
    else:
        print("[NO TEXT FOUND / PURE IMAGE]")
