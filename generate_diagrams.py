from PIL import Image, ImageDraw, ImageFont
import os

asset_dir = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets"
os.makedirs(asset_dir, exist_ok=True)

# 1. Flowchart Diagram (Horizontal 4-Step Pipeline)
# Width: 1800, Height: 420
w, h = 1800, 420
img = Image.new("RGBA", (w, h), (10, 14, 23, 255))
draw = ImageDraw.Draw(img)

steps = [
    ("STEP 1: SENTRY INTAKE", "Optical Camera Stream", "Laplacian Blur & Anti-Spam Gate", (14, 165, 233)),
    ("STEP 2: SPATIAL ROUTER", "OpenStreetMap GIS", "20m Corridor Deduplication", (245, 158, 11)),
    ("STEP 3: ZERO-API PROXY", "Headless Playwright Bot", "Direct Municipal Ingestion", (14, 165, 233)),
    ("STEP 4: CLOSURE AUDIT", "SuperPoint + LightGlue", "3-Tier CV Repair Verification", (16, 185, 129))
]

box_w = 380
box_h = 320
y_start = 50

for idx, (step_title, line1, line2, col) in enumerate(steps):
    x = 40 + idx * 440
    # Card Background
    draw.rounded_rectangle([(x, y_start), (x + box_w, y_start + box_h)], radius=20, fill=(18, 25, 42, 255), outline=col, width=3)
    
    # Top Accent Strip
    draw.rounded_rectangle([(x + 20, y_start + 20), (x + box_w - 20, y_start + 65)], radius=12, fill=col)
    draw.text((x + 35, y_start + 30), step_title, fill=(255, 255, 255))
    
    # Text Details
    draw.text((x + 30, y_start + 110), f"• {line1}", fill=(255, 255, 255))
    draw.text((x + 30, y_start + 160), f"• {line2}", fill=(203, 213, 225))
    draw.text((x + 30, y_start + 220), "Status: 100% Autonomous", fill=(148, 163, 184))

    # Connector Arrow
    if idx < 3:
        arrow_x = x + box_w + 10
        arrow_y = y_start + box_h // 2
        draw.line([(arrow_x, arrow_y), (arrow_x + 35, arrow_y)], fill=(14, 165, 233), width=4)
        draw.polygon([(arrow_x + 45, arrow_y), (arrow_x + 30, arrow_y - 12), (arrow_x + 30, arrow_y + 12)], fill=(14, 165, 233))

img.save(os.path.join(asset_dir, "agent_flowchart.png"))
print("Saved agent_flowchart.png")
