from pptx import Presentation

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
for idx, s in enumerate(prs.slides):
    print(f"Slide {idx+1}: {[sh.name for sh in s.shapes]}")

