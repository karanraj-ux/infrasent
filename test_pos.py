from pptx import Presentation
from pptx.util import Inches

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
slide2 = prs.slides[1]
for s in slide2.shapes:
    if s.name == 'Group 6':
        for sub in s.shapes:
            if sub.name == 'TextBox 10':
                print("Testing setting top on subshape...")
                old_top = sub.top
                sub.top = old_top + Inches(0.1)
                print(f"Old: {old_top}, New: {sub.top}")

