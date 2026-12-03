from pptx import Presentation

prs = Presentation(r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx')
slide2 = prs.slides[1]
for s in slide2.shapes:
    if s.name == 'Group 6':
        for sub in s.shapes:
            if sub.has_text_frame:
                print(f'{sub.name}: word_wrap={sub.text_frame.word_wrap}, margin_left={sub.text_frame.margin_left}')

