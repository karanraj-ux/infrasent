import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

template_path = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\template.pptx"
output_path = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\CivicProof_Colossus_Final_Winning.pptx"

prs = pptx.Presentation(template_path)

# Slide width & height: 18288000 x 10287000 (13.33 x 7.5 inches)
SW = prs.slide_width
SH = prs.slide_height

WHITE = RGBColor(255, 255, 255)
LIGHT_TEXT = RGBColor(226, 232, 240) # Slate 200
MUTED_TEXT = RGBColor(148, 163, 184) # Slate 400
CARD_BG = RGBColor(22, 28, 48)       # Deep slate blue
CARD_BORDER = RGBColor(51, 65, 85)   # Slate 700
BLUE_ACCENT = RGBColor(59, 130, 246) # Blue 500
CYAN_ACCENT = RGBColor(14, 165, 233) # Sky 500
GREEN_ACCENT = RGBColor(16, 185, 129)# Emerald 500
RED_ACCENT = RGBColor(239, 68, 68)   # Red 500
YELLOW_ACCENT = RGBColor(245, 158, 11)# Amber 500

def clear_old_content(slide, keep_count=4):
    all_shapes = list(slide.shapes)
    for s in all_shapes[keep_count:]:
        sp = s._element
        sp.getparent().remove(sp)

def add_header(slide, title_text, subtitle_text):
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(1.85), Inches(11.7), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Arial"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE
    
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.name = "Arial"
        p2.font.size = Pt(13)
        p2.font.color.rgb = CYAN_ACCENT

# ==================== SLIDE 1: TITLE SLIDE ====================
slide1 = prs.slides[0]
clear_old_content(slide1, keep_count=3)

# Team Card
card1 = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.7), Inches(11.7), Inches(4.3))
card1.fill.solid()
card1.fill.fore_color.rgb = RGBColor(15, 23, 42)
card1.line.color.rgb = BLUE_ACCENT
card1.line.width = Pt(2)

tb1 = slide1.shapes.add_textbox(Inches(1.2), Inches(3.0), Inches(11.0), Inches(3.7))
tf1 = tb1.text_frame
tf1.word_wrap = True

p = tf1.paragraphs[0]
p.text = "Team Name: NITRO"
p.font.name = "Arial"
p.font.size = Pt(16)
p.font.bold = True
p.font.color.rgb = CYAN_ACCENT

p = tf1.add_paragraph()
p.text = "CivicProof — Autonomous Public Infrastructure Audit & Zero-API Bridge"
p.font.name = "Arial"
p.font.size = Pt(26)
p.font.bold = True
p.font.color.rgb = WHITE

p = tf1.add_paragraph()
p.text = "Track: Open Innovation  |  Problem Solved: 43% Fake Contractor Closures in Municipal Works"
p.font.name = "Arial"
p.font.size = Pt(13)
p.font.color.rgb = MUTED_TEXT

p = tf1.add_paragraph()
p.text = "\nTeam Lead: Sagar Naik  •  Members: Karan Raj, Sindhu Paradimath, Hema S"
p.font.name = "Arial"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = WHITE

p = tf1.add_paragraph()
p.text = "Key Innovation: Live Camera Lock + OpenStreetMap Auto-Ward + SuperPoint/LightGlue Repair Verification"
p.font.name = "Arial"
p.font.size = Pt(13)
p.font.color.rgb = GREEN_ACCENT

# ==================== SLIDE 2: THE PROBLEM (WHY IT MATTERS) ====================
slide2 = prs.slides[1]
clear_old_content(slide2, keep_count=4)
add_header(slide2, "The Real Public Problem: The 'Fake Repair' Loophole", 
           "Bengaluru received 7.81 Lakh civic complaints in 3.5 years (The Hindu). Why are roads still broken?")

# 3 Horizontal Cards
card_w = Inches(3.64)
card_h = Inches(4.2)
card_y = Inches(2.8)

# Problem 1: Citizens
c1 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), card_y, card_w, card_h)
c1.fill.solid()
c1.fill.fore_color.rgb = CARD_BG
c1.line.color.rgb = RED_ACCENT
c1.line.width = Pt(1.5)

tf = c1.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "1. CITIZEN FRUSTRATION"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = RED_ACCENT
p = tf.add_paragraph()
p.text = "\n• Citizens report potholes, overflowing garbage, and broken streetlights.\n• But tickets disappear into municipal black holes with zero status updates.\n• Result: Citizens lose faith in government and stop reporting hazards entirely."
p.font.size = Pt(12)
p.font.color.rgb = LIGHT_TEXT

# Problem 2: Municipalities
c2 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.8), card_y, card_w, card_h)
c2.fill.solid()
c2.fill.fore_color.rgb = CARD_BG
c2.line.color.rgb = YELLOW_ACCENT
c2.line.width = Pt(1.5)

tf = c2.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "2. SPAM & DUPLICATE NOISE"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = YELLOW_ACCENT
p = tf.add_paragraph()
p.text = "\n• Existing portals allow gallery uploads: flooded with memes, internet stock photos, and non-civic spam.\n• 1 busy pothole triggers 40 identical complaints, overwhelming dispatch staff.\n• 5 complex manual dropdowns force citizens to guess their municipal ward."
p.font.size = Pt(12)
p.font.color.rgb = LIGHT_TEXT

# Problem 3: The Fatal Flaw
c3 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.8), card_y, card_w, card_h)
c3.fill.solid()
c3.fill.fore_color.rgb = CARD_BG
c3.line.color.rgb = RED_ACCENT
c3.line.width = Pt(2)

tf = c3.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "3. FAKE CLOSURES (FATAL FLAW)"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = RED_ACCENT
p = tf.add_paragraph()
p.text = "\n• Contractors mark tickets 'Resolved' by uploading recycled photos, blurred images, or clean roads from other areas.\n• Nobody audits the photo: contracts are billed and closed unchecked.\n• Crores in public tax money leak into ghost repairs that never happened."
p.font.size = Pt(12)
p.font.color.rgb = WHITE

# ==================== SLIDE 3: OUR SOLUTION (CIVICPROOF) ====================
slide3 = prs.slides[2]
clear_old_content(slide3, keep_count=4)
add_header(slide3, "CivicProof: Autonomous Verification, Not Just Reporting", 
           "An independent public accountability loop that bridges directly into government systems.")

# Flow Diagram: 4 Step Cards
f_w = Inches(2.7)
f_h = Inches(4.2)

steps = [
    ("1. LIVE EYE INTAKE", BLUE_ACCENT, "• Live Camera Only\n  Blocks gallery & memes\n• Instant Blur Gate\n  Rejects corrupt shots\n• YOLOv8 AI Detection\n  Tags defect & severity"),
    ("2. OPENSTREETMAP", CYAN_ACCENT, "• GPS Polygon Lock\n  Auto-detects Ward & Zone\n• Zero Manual Dropdowns\n  Citizen never has to guess\n• 20-Meter Dedup\n  Merges nearby duplicates into 1 upvoted ticket"),
    ("3. ZERO-API GOV BOT", YELLOW_ACCENT, "• Headless Playwright Bot\n  Injects verified ticket into official portal\n• Zero Gov Permission\n  Works with legacy BBMP/MCD portals today\n• Extracts Official Ticket ID"),
    ("4. CLOSURE AUDIT", GREEN_ACCENT, "• Computer Vision Audit\n  Locks onto static background landmarks (poles, walls)\n• Before vs After Match\n  Proves exact same spot\n• 3-Tier Safety Gate\n  Auto-verify or human check")
]

for idx, (title, color, desc) in enumerate(steps):
    x = Inches(0.8 + idx * 2.98)
    card = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.8), f_w, f_h)
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = color
    card.line.width = Pt(1.5)
    
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(13)
    p.font.color.rgb = color
    p = tf.add_paragraph()
    p.text = f"\n{desc}"
    p.font.size = Pt(11)
    p.font.color.rgb = LIGHT_TEXT

# ==================== SLIDE 4: THE KILLER USP (CLOSURE VERIFICATION) ====================
slide4 = prs.slides[3]
clear_old_content(slide4, keep_count=4)
add_header(slide4, "The Hero Innovation: How We Stop Fake Contractor Closures", 
           "SuperPoint / LightGlue structural background lock: Proving the repair actually happened at the exact location.")

# Left Box: Real Repair
box_l = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.8), Inches(5.6), Inches(4.2))
box_l.fill.solid()
box_l.fill.fore_color.rgb = CARD_BG
box_l.line.color.rgb = GREEN_ACCENT
box_l.line.width = Pt(2)

tf = box_l.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.25)
p = tf.paragraphs[0]
p.text = "✓ REAL REPAIR DETECTED (AUTO-APPROVED)"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = GREEN_ACCENT
p = tf.add_paragraph()
p.text = "\n[ CITIZEN BEFORE PHOTO ]   vs   [ CONTRACTOR AFTER PHOTO ]\n• Background Keypoints (Pole, Wall, Shopfront): 94% Match\n• Defect Mask (Pothole area): 0% Defect Remaining (Fresh Asphalt)\n\nSTATUS: APPROVED IN 3 SECONDS\n• Contractor payout released from escrow\n• Citizen notified with visual proof confirmation"
p.font.size = Pt(12)
p.font.color.rgb = LIGHT_TEXT

# Right Box: Fake Repair
box_r = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2.8), Inches(5.7), Inches(4.2))
box_r.fill.solid()
box_r.fill.fore_color.rgb = CARD_BG
box_r.line.color.rgb = RED_ACCENT
box_r.line.width = Pt(2)

tf = box_r.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.25)
p = tf.paragraphs[0]
p.text = "✗ FAKE REPAIR BLOCKED (FRAUD FLAGGED)"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = RED_ACCENT
p = tf.add_paragraph()
p.text = "\n[ CITIZEN BEFORE PHOTO ]   vs   [ CONTRACTOR AFTER PHOTO ]\n• Contractor uploads clean road photo from a different ward\n• Background Keypoints: 12% Match (Structural Mismatch)\n\nSTATUS: FLAGGED FOR REVIEW\n• Ticket kept strictly OPEN on public portal\n• Auto-deducts contractor SLA reliability score\n• Prevents fraudulent municipal fund leakage"
p.font.size = Pt(12)
p.font.color.rgb = WHITE

# ==================== SLIDE 5: 3-TIER SAFETY GATE & COMPETITOR COMPARISON ====================
slide5 = prs.slides[4]
clear_old_content(slide5, keep_count=4)
add_header(slide5, "What Sets Us Apart: Three-Tier Safety Gate & Competitive Edge", 
           "AI makes decisions, but humans hold the final veto. No blind closures.")

# Left Card: 3 Tier Cascade
c_left = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.8), Inches(5.6), Inches(4.2))
c_left.fill.solid()
c_left.fill.fore_color.rgb = CARD_BG
c_left.line.color.rgb = BLUE_ACCENT
c_left.line.width = Pt(1.5)

tf = c_left.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "THREE-TIER HUMAN-IN-THE-LOOP SAFETY GATE"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = CYAN_ACCENT
p = tf.add_paragraph()
p.text = "\n• TIER 1: HIGH CV MATCH (>85%)\n  Background verified + defect gone -> Auto-closes ticket.\n\n• TIER 2: AMBIGUOUS EDGE CASES (50% - 84%)\n  Different angle, night lighting, or rain -> Sent to Community Review Queue (Citizen & ward peers vote with 1 tap).\n\n• TIER 3: STRUCTURAL MISMATCH (<50%)\n  Different street or recycled stock photo -> Fraud Alert triggered."
p.font.size = Pt(11)
p.font.color.rgb = LIGHT_TEXT

# Right Card: Comparison Table
c_right = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2.8), Inches(5.7), Inches(4.2))
c_right.fill.solid()
c_right.fill.fore_color.rgb = CARD_BG
c_right.line.color.rgb = GREEN_ACCENT
c_right.line.width = Pt(1.5)

tf = c_right.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "WHY CIVICPROOF WINS VS TRADITIONAL PORTALS"
p.font.bold = True
p.font.size = Pt(13)
p.font.color.rgb = GREEN_ACCENT
p = tf.add_paragraph()
p.text = "\n1. Legacy Portals (Sahaaya / Swachhata):\n   • Unverified closures (officers self-report fix)\n   • High spam from unvalidated gallery uploads\n\n2. Standard Hackathon Projects:\n   • Assumes municipal governments will buy their app\n   • Basic classification only; no closure audit\n\n3. CivicProof (Our Solution):\n   • Zero-API Headless Proxy: Works with live portals on Day 1\n   • Mathematical CV closure proof: Stops fake contractor billing"
p.font.size = Pt(11)
p.font.color.rgb = LIGHT_TEXT

# ==================== SLIDE 6: 24-HOUR SCOPE & IMPACT ====================
slide6 = prs.slides[5]
clear_old_content(slide6, keep_count=4)
add_header(slide6, "24-Hour Hackathon Reality: Built, Working, and Deployed", 
           "Trimming the noise to a bulletproof, working core demonstration.")

card_w6 = Inches(3.64)
card_h6 = Inches(4.2)

# Card 1: Live Demo
cd1 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.8), card_w6, card_h6)
cd1.fill.solid()
cd1.fill.fore_color.rgb = CARD_BG
cd1.line.color.rgb = GREEN_ACCENT
cd1.line.width = Pt(1.5)
tf = cd1.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "LIVE WORKING DEMO SLICE"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = GREEN_ACCENT
p = tf.add_paragraph()
p.text = "\n✓ Live Camera Viewport\n  HTML5 video stream locking live optical frames.\n\n✓ OpenStreetMap GIS Auto-Ward\n  Instant GPS ward assignment without dropdowns.\n\n✓ Side-by-Side Audit Screen\n  Demonstrates live detection of a fake repair vs real repair."
p.font.size = Pt(11)
p.font.color.rgb = LIGHT_TEXT

# Card 2: Tech Stack
cd2 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.8), Inches(2.8), card_w6, card_h6)
cd2.fill.solid()
cd2.fill.fore_color.rgb = CARD_BG
cd2.line.color.rgb = BLUE_ACCENT
cd2.line.width = Pt(1.5)
tf = cd2.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "HONEST 24H TECH STACK"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = CYAN_ACCENT
p = tf.add_paragraph()
p.text = "\n• Frontend: React 18, Tailwind CSS, Leaflet/OSM GIS\n• Backend: FastAPI (Python), SQLite/PostGIS, Uvicorn\n• Vision Models: YOLOv8-Civic, OpenCV Laplacian Filter\n• Verification Core: LightGlue Structural Keypoint Matcher\n• Automation: Playwright Headless Municipal Proxy"
p.font.size = Pt(11)
p.font.color.rgb = LIGHT_TEXT

# Card 3: Measurable Impact
cd3 = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.8), Inches(2.8), card_w6, card_h6)
cd3.fill.solid()
cd3.fill.fore_color.rgb = CARD_BG
cd3.line.color.rgb = YELLOW_ACCENT
cd3.line.width = Pt(1.5)
tf = cd3.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "MEASURABLE REAL IMPACT"
p.font.bold = True
p.font.size = Pt(14)
p.font.color.rgb = YELLOW_ACCENT
p = tf.add_paragraph()
p.text = "\n• 100% Verified Evidence: Zero unverified stock photos enter or close municipal records.\n\n• Zero Adoption Barrier: Injects into existing government portals without waiting for IT procurement.\n\n• Fiscal Protection: Stops crores in fraudulent payouts for ghost repairs."
p.font.size = Pt(11)
p.font.color.rgb = LIGHT_TEXT

# ==================== SLIDE 7: THANK YOU & CALL TO ACTION ====================
slide7 = prs.slides[6]
clear_old_content(slide7, keep_count=7)

# Big CTA Box
cta = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(4.5), Inches(10.3), Inches(3.2))
cta.fill.solid()
cta.fill.fore_color.rgb = CARD_BG
cta.line.color.rgb = GREEN_ACCENT
cta.line.width = Pt(2)

tf = cta.text_frame
tf.word_wrap = True
tf.margin_left = tf.margin_right = tf.margin_top = Inches(0.4)
p = tf.paragraphs[0]
p.text = "\"Everyone files complaints. We verify the truth.\""
p.alignment = PP_ALIGN.CENTER
p.font.bold = True
p.font.size = Pt(22)
p.font.color.rgb = WHITE

p = tf.add_paragraph()
p.text = "\nCivicProof: Holding public infrastructure accountable through transparent computer vision."
p.alignment = PP_ALIGN.CENTER
p.font.size = Pt(14)
p.font.color.rgb = CYAN_ACCENT

p = tf.add_paragraph()
p.text = "\nReady for Live Demo  •  Team NITRO (Open Innovation)"
p.alignment = PP_ALIGN.CENTER
p.font.bold = True
p.font.size = Pt(15)
p.font.color.rgb = GREEN_ACCENT

prs.save(output_path)
print("Successfully generated:", output_path)
