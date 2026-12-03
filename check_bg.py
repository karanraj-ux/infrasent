from pptx import Presentation

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
slide = prs.slides[0]
for s in slide.shapes:
    print(f'Shape {s.name}: fill_type={s.fill.type if hasattr(s, "fill") else None}')
    if hasattr(s, 'fill') and s.fill.type:
        try:
            print(f'  color={s.fill.fore_color.rgb}')
        except:
            pass

