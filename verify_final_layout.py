from pptx import Presentation
from pptx.util import Inches

prs = Presentation(r'C:\Users\kr378\Downloads\CivicAI_Hackathon_Submission.pptx')
for idx, slide in enumerate(prs.slides):
    print(f'=== SLIDE {idx+1} ===')
    for s in slide.shapes:
        if s.has_text_frame:
            p_text = ' '.join([p.text.strip() for p in s.text_frame.paragraphs if p.text.strip()])
            print(f'  Shape [{s.name}] top={s.top/Inches(1):.2f}, left={s.left/Inches(1):.2f}, w={s.width/Inches(1):.2f}, h={s.height/Inches(1):.2f}: "{p_text[:40]}"')
        if hasattr(s, 'shapes'):
            for sub in s.shapes:
                if sub.has_text_frame:
                    p_text = ' '.join([p.text.strip() for p in sub.text_frame.paragraphs if p.text.strip()])
                    abs_top = (s.top + sub.top) / Inches(1)
                    abs_left = (s.left + sub.left) / Inches(1)
                    print(f'    Group [{sub.name}] ABS_POS=({abs_left:.2f}, {abs_top:.2f}), size=({sub.width/Inches(1):.2f}x{sub.height/Inches(1):.2f}): "{p_text[:40]}"')

