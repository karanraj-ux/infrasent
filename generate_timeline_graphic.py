from PIL import Image, ImageDraw, ImageFont
import os

asset_dir = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets"

def get_font(size=20, bold=False):
    try:
        name = "arialbd.ttf" if bold else "arial.ttf"
        return ImageFont.truetype(name, size)
    except:
        return ImageFont.load_default()

f_title = get_font(26, bold=True)
f_head = get_font(20, bold=True)
f_sub = get_font(16, bold=False)
f_bold = get_font(17, bold=True)

# 1800 x 480
w, h = 1800, 480
img = Image.new("RGBA", (w, h), (10, 14, 23, 255))
d = ImageDraw.Draw(img)

hours_data = [
    ("HOURS 00 - 06", "Sensing & Sentry Intake", "Sagar Naik & Karan Raj",
     "• WebRTC optical stream lock\n• Laplacian blur filtering\n• YOLOv8 road defect sentry\n• Rejects room/meme uploads", (14, 165, 233)),
     
    ("HOURS 06 - 12", "Spatial Deduplication & GIS", "Sindhu P. & Hema S.",
     "• OpenStreetMap ward boundaries\n• GPS polygon lock (ST_Contains)\n• 20m spatial hazard cluster\n• Auto-deduplicates reports", (245, 158, 11)),
     
    ("HOURS 12 - 18", "Zero-API Headless Proxy", "Sagar Naik & Hema S.",
     "• Headless Playwright worker\n• BBMP Sahaaya auto-injection\n• Fetches Gov Ticket ID\n• Existing ticket audit mode", (14, 165, 233)),
     
    ("HOURS 18 - 24", "CV Closure Audit & Ledger", "All 4 Team Members",
     "• Two-stage CV keypoint matcher\n• Matches background curbs/poles\n• 3-Tier Human Safety Gate\n• Public verification scoreboard", (16, 185, 129))
]

c_w = 405
for i, (hrs, title, owner, tasks, col) in enumerate(hours_data):
    x = 35 + i * 440
    y = 30
    d.rounded_rectangle([(x, y), (x + c_w, y + 420)], radius=22, fill=(18, 25, 42, 255), outline=col, width=3)
    
    # Top badge
    d.rounded_rectangle([(x + 15, y + 15), (x + c_w - 15, y + 65)], radius=12, fill=col)
    d.text((x + 28, y + 26), hrs, font=f_head, fill=(255, 255, 255))
    
    d.text((x + 20, y + 85), title, font=f_bold, fill=col)
    d.text((x + 20, y + 115), f"Lead: {owner}", font=f_sub, fill=(148, 163, 184))
    
    lines = tasks.split("\n")
    for li, line in enumerate(lines):
        d.text((x + 20, y + 160 + li * 38), line, font=f_sub, fill=(226, 232, 240))
        
    d.rounded_rectangle([(x + 20, y + 335), (x + c_w - 20, y + 390)], radius=12, fill=(10, 14, 23, 255), outline=(45, 59, 85), width=2)
    d.text((x + 35, y + 350), "Sprint Milestone Complete", font=f_sub, fill=(16, 185, 129))
    
    if i < 3:
        ax = x + c_w + 5
        ay = y + 210
        d.line([(ax, ay), (ax + 30, ay)], fill=(14, 165, 233), width=4)
        d.polygon([(ax + 35, ay), (ax + 24, ay - 10), (ax + 24, ay + 10)], fill=(14, 165, 233))

img.save(os.path.join(asset_dir, "sprint_timeline.png"))
print("Saved sprint_timeline.png!")
