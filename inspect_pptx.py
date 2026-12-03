import pptx

prs = pptx.Presentation("C:/Users/kr378/.gemini/antigravity/scratch/civicai/template.pptx")
print("Total slides:", len(prs.slides))
print("Slide width, height:", prs.slide_width, prs.slide_height)

for idx, slide in enumerate(prs.slides):
    print(f"\n--- SLIDE {idx+1} ---")
    print(f"Shapes count: {len(slide.shapes)}")
    for shape in slide.shapes:
        if shape.has_text_frame:
            text = shape.text_frame.text.strip().replace('\n', ' ')
            if text:
                print(f"  [Text]: {text[:150]}")
