from PIL import Image, ImageDraw, ImageFont
import os

asset_dir = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets"
os.makedirs(asset_dir, exist_ok=True)

# Helper function to get default font
def get_font(size=20):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except:
        return ImageFont.load_default()

font_title = get_font(28)
font_heading = get_font(22)
font_body = get_font(18)
font_small = get_font(15)

# ==================== GRAPHIC 1: SLIDE 2 PROBLEM INFOGRAPHIC ====================
# 1600 x 480
w, h = 1600, 480
img1 = Image.new("RGBA", (w, h), (10, 14, 23, 255))
d1 = ImageDraw.Draw(img1)

p_cards = [
    ("1. ROAD HAZARDS", "Deep Potholes, Open Manholes, Sludge", "Causes fatal two-wheeler crashes and 45-min transit gridlocks on commuter roads.", (244, 63, 94)),
    ("2. MUNICIPAL VOID", "7.8 Lakh Complaints Ignored", "Government portals collect tickets, but complaints vanish with zero status updates.", (245, 158, 11)),
    ("3. UNVERIFIED CLOSURE", "Tickets Closed Without Inspection", "Officers mark 'Resolved' without physical proof. The public has no record to challenge it.", (244, 63, 94))
]

c_w = 480
c_h = 420
for i, (title, sub, body, col) in enumerate(p_cards):
    x = 40 + i * 520
    y = 30
    d1.rounded_rectangle([(x, y), (x + c_w, y + c_h)], radius=24, fill=(18, 25, 42, 255), outline=col, width=3)
    # Header strip
    d1.rounded_rectangle([(x + 20, y + 20), (x + c_w - 20, y + 75)], radius=14, fill=col)
    d1.text((x + 35, y + 32), title, font=font_heading, fill=(255, 255, 255))
    d1.text((x + 30, y + 105), sub, font=font_heading, fill=col)
    
    # Body text wrapped
    d1.text((x + 30, y + 160), "• Problem:", font=font_body, fill=(255, 255, 255))
    d1.text((x + 30, y + 195), body[:45], font=font_small, fill=(203, 213, 225))
    d1.text((x + 30, y + 225), body[45:90], font=font_small, fill=(203, 213, 225))
    if len(body) > 90:
        d1.text((x + 30, y + 255), body[90:], font=font_small, fill=(203, 213, 225))
    
    d1.rounded_rectangle([(x + 30, y + 330), (x + c_w - 30, y + 380)], radius=12, fill=(10, 14, 23, 255), outline=(45, 59, 85), width=2)
    d1.text((x + 50, y + 345), "Impact: Public Safety Risk", font=font_small, fill=(244, 63, 94) if i!=1 else (245, 158, 11))

img1.save(os.path.join(asset_dir, "problem_infographic.png"))
print("Saved problem_infographic.png")

# ==================== GRAPHIC 2: SLIDE 4 AGENT FLOW DIAGRAM ====================
w, h = 1600, 480
img2 = Image.new("RGBA", (w, h), (10, 14, 23, 255))
d2 = ImageDraw.Draw(img2)

agent_steps = [
    ("AGENT 1: INTAKE SENTRY", "Live Camera + GPS", "Blocks gallery & memes\nAuto-snaps OSM ward", (14, 165, 233)),
    ("AGENT 2: ZERO-API PROXY", "Headless Browser Bot", "Auto-files into BBMP\nFetches Gov Ticket ID", (245, 158, 11)),
    ("AGENT 3: AUDIT AGENT", "SuperPoint CV Matcher", "Compares background poles\nFlags unverified fixes", (16, 185, 129))
]

c_w = 460
for i, (title, sub, body, col) in enumerate(agent_steps):
    x = 40 + i * 530
    y = 40
    d2.rounded_rectangle([(x, y), (x + c_w, y + 400)], radius=24, fill=(18, 25, 42, 255), outline=col, width=3)
    d2.rounded_rectangle([(x + 20, y + 20), (x + c_w - 20, y + 75)], radius=14, fill=col)
    d2.text((x + 35, y + 32), title, font=font_heading, fill=(255, 255, 255))
    d2.text((x + 30, y + 110), f"Role: {sub}", font=font_heading, fill=col)
    
    lines = body.split("\n")
    for li, line in enumerate(lines):
        d2.text((x + 30, y + 175 + li * 40), f"✓ {line}", font=font_body, fill=(226, 232, 240))
        
    d2.rounded_rectangle([(x + 30, y + 310), (x + c_w - 30, y + 365)], radius=12, fill=(10, 14, 23, 255), outline=(45, 59, 85), width=2)
    d2.text((x + 50, y + 325), "Autonomous Execution", font=font_small, fill=(14, 165, 233))
    
    # Arrow
    if i < 2:
        ax = x + c_w + 10
        ay = y + 200
        d2.line([(ax, ay), (ax + 50, ay)], fill=(14, 165, 233), width=5)
        d2.polygon([(ax + 60, ay), (ax + 45, ay - 14), (ax + 45, ay + 14)], fill=(14, 165, 233))

img2.save(os.path.join(asset_dir, "agent_3loop.png"))
print("Saved agent_3loop.png")

# ==================== GRAPHIC 3: SLIDE 5 BEFORE VS AFTER AUDIT INFOGRAPHIC ====================
w, h = 1600, 480
img3 = Image.new("RGBA", (w, h), (10, 14, 23, 255))
d3 = ImageDraw.Draw(img3)

# Left Box: Genuine Fix
d3.rounded_rectangle([(40, 30), (760, 450)], radius=24, fill=(18, 25, 42, 255), outline=(16, 185, 129), width=3)
d3.rounded_rectangle([(60, 50), (740, 105)], radius=14, fill=(16, 185, 129))
d3.text((80, 62), "CASE A: GENUINE ROAD REPAIR (VERIFIED)", font=font_heading, fill=(255, 255, 255))

d3.text((80, 135), "• Background Landmarks (Pole, Wall, Curb): 93.6% Match", font=font_body, fill=(255, 255, 255))
d3.text((80, 180), "• Defect Zone: High-texture pothole replaced with asphalt", font=font_body, fill=(203, 213, 225))
d3.text((80, 225), "• Mathematical Homography: Background geometry aligns", font=font_body, fill=(203, 213, 225))

d3.rounded_rectangle([(80, 290), (720, 390)], radius=16, fill=(10, 14, 23, 255), outline=(16, 185, 129), width=2)
d3.text((100, 310), "VERDICT: AUTO-VERIFIED AS REPAIRED", font=font_heading, fill=(16, 185, 129))
d3.text((100, 350), "Status: Marked genuinely resolved on Public Transparency Ledger", font=font_small, fill=(226, 232, 240))

# Right Box: False Closure
d3.rounded_rectangle([(840, 30), (1560, 450)], radius=24, fill=(18, 25, 42, 255), outline=(244, 63, 94), width=3)
d3.rounded_rectangle([(860, 50), (1540, 105)], radius=14, fill=(244, 63, 94))
d3.text((880, 62), "CASE B: UNVERIFIED / WRONG SITE CLOSURE", font=font_heading, fill=(255, 255, 255))

d3.text((880, 135), "• Background Landmarks: 14.2% Match (Mismatch)", font=font_body, fill=(255, 255, 255))
d3.text((880, 180), "• Uploaded photo depicts a clean road from another area", font=font_body, fill=(203, 213, 225))
d3.text((880, 225), "• Mathematical Homography: RANSAC inliers < 10%", font=font_body, fill=(203, 213, 225))

d3.rounded_rectangle([(880, 290), (1520, 390)], radius=16, fill=(10, 14, 23, 255), outline=(244, 63, 94), width=2)
d3.text((900, 310), "VERDICT: CLOSURE REJECTED / DISPUTED", font=font_heading, fill=(244, 63, 94))
d3.text((900, 350), "Status: Kept OPEN on Public Map; Community vote requested", font=font_small, fill=(226, 232, 240))

img3.save(os.path.join(asset_dir, "audit_infographic.png"))
print("Saved audit_infographic.png")
