from pptx import Presentation
from pptx.util import Inches

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')

for i in range(1, 6):
    slide = prs.slides[i]
    print(f'=== SLIDE {i+1} Group 6 details ===')
    for s in slide.shapes:
        if s.name == 'Group 6':
            for sub in s.shapes:
                print(f'  [{sub.name}] type={sub.shape_type} pos=({sub.left/Inches(1):.2f}, {sub.top/Inches(1):.2f}), size=({sub.width/Inches(1):.2f} x {sub.height/Inches(1):.2f})')
                if hasattr(sub, 'shapes'):
                    for sub2 in sub.shapes:
                        print(f'    [{sub2.name}] type={sub2.shape_type} pos=({sub2.left/Inches(1):.2f}, {sub2.top/Inches(1):.2f}), size=({sub2.width/Inches(1):.2f} x {sub2.height/Inches(1):.2f})')

