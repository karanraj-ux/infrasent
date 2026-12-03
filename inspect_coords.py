from pptx import Presentation
from pptx.util import Inches

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')

for i in range(1, 6): # Slides 2 to 6
    slide = prs.slides[i]
    print(f'=== SLIDE {i+1} ===')
    for s in slide.shapes:
        if s.name == 'Group 6':
            print(f'Group 6: left={s.left/Inches(1):.2f}, top={s.top/Inches(1):.2f}, width={s.width/Inches(1):.2f}, height={s.height/Inches(1):.2f}')
            for sub in s.shapes:
                if sub.has_text_frame:
                    print(f'  [{sub.name}] pos=({sub.left/Inches(1):.2f}, {sub.top/Inches(1):.2f}), size=({sub.width/Inches(1):.2f} x {sub.height/Inches(1):.2f}): "{sub.text_frame.text.strip()}"')

