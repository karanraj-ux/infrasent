import pypdf

reader = pypdf.PdfReader(r"C:\Users\kr378\Downloads\NitroXSpark_SmartMobility.pdf")
print("Slide 4 text:\n", reader.pages[3].extract_text())
print("\nSlide 6 text:\n", reader.pages[5].extract_text())
