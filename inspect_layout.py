import pptx
from pptx.enum.shapes import MSO_SHAPE

prs = pptx.Presentation("C:/Users/kr378/.gemini/antigravity/scratch/civicai/template.pptx")
for i, slide in enumerate(prs.slides):
    print(f"\n=== SLIDE {i+1} ===")
    for j, shape in enumerate(slide.shapes):
        t = shape.text_frame.text[:60] if shape.has_text_frame else "NO_TEXT"
        print(f"Shape {j}: {shape.name}, type={shape.shape_type}, left={shape.left}, top={shape.top}, w={shape.width}, h={shape.height}, text={t.strip()}")
