from pptx import Presentation
from pptx.util import Inches

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
for idx, slide in enumerate(prs.slides):
    print(f'=== SLIDE {idx+1} ===')
    for s in slide.shapes:
        if s.has_text_frame:
            p_text = ' '.join([p.text.strip() for p in s.text_frame.paragraphs if p.text.strip()])
            print(f'  Shape [{s.name}] top={s.top/Inches(1):.2f}, left={s.left/Inches(1):.2f}, w={s.width/Inches(1):.2f}, h={s.height/Inches(1):.2f}: "{p_text[:60]}"')
        if hasattr(s, 'shapes'):
            print(f'  Group [{s.name}] top={s.top/Inches(1):.2f}, left={s.left/Inches(1):.2f}, w={s.width/Inches(1):.2f}, h={s.height/Inches(1):.2f}')
            for sub in s.shapes:
                if sub.has_text_frame:
                    p_text = ' '.join([p.text.strip() for p in sub.text_frame.paragraphs if p.text.strip()])
                    # calculate absolute top if in group:
                    abs_top = (s.top + sub.top) / Inches(1)
                    abs_left = (s.left + sub.left) / Inches(1)
                    print(f'    Sub [{sub.name}] rel_pos=({sub.left/Inches(1):.2f}, {sub.top/Inches(1):.2f}), ABS_TOP={abs_top:.2f}: "{p_text[:60]}"')

