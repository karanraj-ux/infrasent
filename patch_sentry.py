from PIL import Image, ImageDraw, ImageFont

img_path = r"C:\Users\kr378\.gemini\antigravity\brain\217c81db-c2dc-4b0b-ad82-d714bb9e0cfa\.user_uploaded\media_1794037961725_9c98a555.jpg"
im = Image.open(img_path)

draw = ImageDraw.Draw(im)

# Top Left Logo & Title area: x: 10 to 220, y: 0 to 45
draw.rectangle([(10, 0), (240, 42)], fill=(11, 15, 25))

try:
    font_logo = ImageFont.truetype("arialbd.ttf", 22)
    font_sub = ImageFont.truetype("arial.ttf", 11)
except:
    font_logo = font_sub = ImageFont.load_default()

draw.text((20, 4), "InfraSent", fill=(14, 165, 233), font=font_logo)
draw.text((120, 8), "AI Agent", fill=(16, 185, 129), font=font_sub)
draw.text((20, 26), "Smart Mobility & Infrastructure Audit", fill=(148, 163, 184), font=font_sub)

im.save(r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets\sentry_infrasent_clean.jpg", quality=95)
print("Saved clean InfraSent sentry screenshot!")
