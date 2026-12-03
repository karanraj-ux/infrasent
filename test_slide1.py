from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
slide1 = prs.slides[0]

for sh in slide1.shapes:
    if sh.name == 'TextBox 11':
        tf = sh.text_frame
        print(f"Original paragraphs count: {len(tf.paragraphs)}")
        for idx, p in enumerate(tf.paragraphs):
            print(f"  P{idx}: '{p.text}'")


