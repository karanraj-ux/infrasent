from PIL import Image, ImageDraw, ImageFont

# Crop media_1794037969811_625e3d68.jpg
img_path = r"C:\Users\kr378\.gemini\antigravity\brain\217c81db-c2dc-4b0b-ad82-d714bb9e0cfa\.user_uploaded\media_1794037969811_625e3d68.jpg"
im = Image.open(img_path)
w, h = im.size

# Overwrite header bar with InfraSent & Bengaluru road hazard details
draw = ImageDraw.Draw(im)

# 1. Redraw ticket title bar
# Ticket header area: y from ~30 to 180, x from ~20 to 500
draw.rectangle([(10, 40), (520, 190)], fill=(11, 15, 25))

try:
    font_bold = ImageFont.truetype("arialbd.ttf", 20)
    font_sub = ImageFont.truetype("arial.ttf", 16)
    font_tag = ImageFont.truetype("arialbd.ttf", 14)
except:
    font_bold = font_sub = font_tag = ImageFont.load_default()

draw.text((20, 50), "#BBMP-2026-249247", fill=(14, 165, 233), font=font_tag)
draw.rounded_rectangle([(180, 48), (280, 72)], radius=6, fill=(245, 158, 11))
draw.text((192, 52), "POTHOLE", fill=(0, 0, 0), font=font_tag)

draw.text((20, 85), "Lethal Asphalt Trench on Arterial Road", fill=(255, 255, 255), font=font_bold)
draw.text((20, 115), "Outer Ring Road - Hoskote Corridor, Bengaluru", fill=(16, 185, 129), font=font_sub)

im.save(r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets\audit_bengaluru_clean.jpg", quality=95)
print("Saved clean Bengaluru audit screenshot!")
