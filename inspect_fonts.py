from pptx import Presentation

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')

for i, s in enumerate(prs.slides):
    print(f'=== SLIDE {i+1} ===')
    for sh in s.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    print(f'  [{sh.name}]: "{r.text[:30]}" font={r.font.name} size={r.font.size.pt if r.font.size else None} bold={r.font.bold}')
        if hasattr(sh, 'shapes'):
            for sub in sh.shapes:
                if sub.has_text_frame:
                    for p in sub.text_frame.paragraphs:
                        for r in p.runs:
                            print(f'  Group [{sub.name}]: "{r.text[:30]}" font={r.font.name} size={r.font.size.pt if r.font.size else None} bold={r.font.bold}')

