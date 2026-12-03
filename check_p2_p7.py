import pypdf

reader = pypdf.PdfReader(r"C:\Users\kr378\Downloads\NitroXSpark_SmartMobility.pdf")
print("=== PAGE 2 ===")
print(reader.pages[1].extract_text())
print("\n=== PAGE 7 ===")
print(reader.pages[6].extract_text())
