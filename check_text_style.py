from pptx import Presentation

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
slide1 = prs.slides[0]
for sh in slide1.shapes:
    if sh.has_text_frame:
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                color = None
                try:
                    color = r.font.color.rgb
                except:
                    pass
                print(f'Slide 1 {sh.name}: "{r.text}" color={color}')

slide2 = prs.slides[1]
for sh in slide2.shapes:
    if hasattr(sh, 'shapes'):
        for sub in sh.shapes:
            if sub.has_text_frame:
                for p in sub.text_frame.paragraphs:
                    for r in p.runs:
                        color = None
                        try:
                            color = r.font.color.rgb
                        except:
                            pass
                        print(f'Slide 2 Group {sub.name}: "{r.text}" color={color}')

