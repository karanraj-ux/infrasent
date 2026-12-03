from PIL import Image, ImageDraw, ImageFont
import os

os.makedirs(r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets", exist_ok=True)
asset_dir = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets"

def make_badge(name, text, bg_col, text_col, w=400, h=80):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # rounded rectangle
    draw.rounded_rectangle([(4, 4), (w-4, h-4)], radius=18, fill=bg_col, outline=text_col, width=3)
    img.save(os.path.join(asset_dir, f"{name}.png"))
    print(f"Saved {name}.png")

make_badge("badge_tier1", "TIER 1: AUTO-APPROVED (93.6% MATCH)", (16, 185, 129, 230), (255, 255, 255, 255), 500, 70)
make_badge("badge_tier3", "TIER 3: FRAUD BLOCKED (14.2% MATCH)", (244, 63, 94, 230), (255, 255, 255, 255), 500, 70)
make_badge("badge_agent", "AUTONOMOUS INFRASTRUCTURE AGENT", (14, 165, 233, 230), (255, 255, 255, 255), 500, 70)
