import pptx

prs = pptx.Presentation(r'C:\Users\kr378\Downloads\InfraSent_SmartMobility.pptx')
for s_idx, slide in enumerate(prs.slides, 1):
    print(f'=== SLIDE {s_idx} ===')
    for sh_idx, shape in enumerate(slide.shapes):
        if shape.has_text_frame:
            for p_idx, p in enumerate(shape.text_frame.paragraphs):
                text = p.text.strip()
                if not text:
                    continue
                font = p.font
                color = None
                try:
                    if font.color and font.color.type == 1: # RGB
                        color = str(font.color.rgb)
                    else:
                        color = f"Type: {getattr(font.color, 'type', None)}"
                except Exception as e:
                    color = f'ERR: {e}'
                print(f'  [Sh {sh_idx} P {p_idx}] Color: {color} | Text: {repr(text[:50])}')
