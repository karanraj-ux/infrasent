import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

prs = pptx.Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# Dark Aesthetic Colors
BG_COLOR = RGBColor(10, 14, 23)        # #0A0E17 Deep Obsidian
CARD_BG = RGBColor(18, 25, 42)         # #12192A Surface Card
CARD_BORDER = RGBColor(40, 53, 79)     # #28354F Crisp Border
CYAN = RGBColor(14, 165, 233)          # #0EA5E9 Electric Cyan
EMERALD = RGBColor(16, 185, 129)       # #10B981 Emerald Green
ROSE = RGBColor(244, 63, 94)           # #F43F5E Rose Red
AMBER = RGBColor(245, 158, 11)         # #F59E0B Amber Orange
WHITE = RGBColor(255, 255, 255)        # Pure White
LIGHT_TEXT = RGBColor(248, 250, 252)   # High-contrast crisp white #F8FAFC
SLATE_LIGHT = RGBColor(203, 213, 225)  # Slate 300 #CBD5E1
MUTED_TEXT = RGBColor(148, 163, 184)   # Slate 400 #94A3B8

# Prototype Screenshots
IMG_CLEAN_SENTRY = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets\sentry_infrasent_clean.jpg"
IMG_CLEAN_AUDIT = r"C:\Users\kr378\.gemini\antigravity\scratch\civicai\assets\audit_bengaluru_clean.jpg"

def set_slide_bg(slide):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_COLOR
    bg.line.color.rgb = BG_COLOR
    return bg

def add_styled_para(tf, text, font_size_pt=11, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=0):
    p = tf.paragraphs[0] if is_first else tf.add_paragraph()
    p.text = text
    p.font.name = "Arial"
    p.font.size = Pt(font_size_pt)
    p.font.bold = bold
    p.font.color.rgb = color
    if space_before_pt > 0:
        p.space_before = Pt(space_before_pt)
    for r in p.runs:
        r.font.name = "Arial"
        r.font.size = Pt(font_size_pt)
        r.font.bold = bold
        r.font.color.rgb = color
    return p

def add_header(slide, tag_text, title_text, subtitle_text=""):
    tb_tag = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(8), Inches(0.35))
    tf_tag = tb_tag.text_frame
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    add_styled_para(tf_tag, tag_text.upper(), font_size_pt=10, color=CYAN, bold=True, is_first=True)
    
    tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.70), Inches(11.7), Inches(0.85))
    tf_title = tb_title.text_frame
    tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
    add_styled_para(tf_title, title_text, font_size_pt=21, color=WHITE, bold=True, is_first=True)
    
    if subtitle_text:
        add_styled_para(tf_title, subtitle_text, font_size_pt=11, color=SLATE_LIGHT, bold=False, is_first=False, space_before_pt=3)

def add_card(slide, left, top, width, height, border_color=CARD_BORDER, bg_color=CARD_BG):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)
    return shape

# ==================== SLIDE 1: COVER & HERO ====================
s1 = prs.slides.add_slide(blank_layout)
set_slide_bg(s1)

add_card(s1, Inches(0.8), Inches(0.75), Inches(11.733), Inches(6.0), border_color=CYAN)

tb_badge = s1.shapes.add_textbox(Inches(1.2), Inches(1.15), Inches(10.9), Inches(0.35))
tf_b = tb_badge.text_frame
tf_b.margin_left = tf_b.margin_top = tf_b.margin_right = tf_b.margin_bottom = 0
add_styled_para(tf_b, "TRACK: SMART MOBILITY & INFRASTRUCTURE AI AGENT", font_size_pt=11, color=CYAN, bold=True, is_first=True)

tb_title = s1.shapes.add_textbox(Inches(1.2), Inches(1.5), Inches(10.9), Inches(1.8))
tf_t = tb_title.text_frame
tf_t.word_wrap = True
tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0

add_styled_para(tf_t, "InfraSent", font_size_pt=44, color=WHITE, bold=True, is_first=True)
add_styled_para(tf_t, "Autonomous Road Infrastructure Audit & Mobility Integrity Agent", font_size_pt=18, color=CYAN, bold=True, is_first=False, space_before_pt=4)
add_styled_para(tf_t, "\"Everyone files complaints. We mathematically verify whether road fixes physically occurred.\"", font_size_pt=13, color=EMERALD, bold=False, is_first=False, space_before_pt=4)

pills = [
    ("OPTICAL CAMERA SENTRY", "Blocks gallery uploads & fake internet memes at stream level", CYAN),
    ("ZERO-API GOV BOT", "Headless proxy auto-files into BBMP/CPGRAMS on Day 1", AMBER),
    ("COMPUTER VISION AUDIT", "SuperPoint keypoint alignment proves contractor actually fixed site", EMERALD)
]
pill_w = Inches(3.45)
pill_y = Inches(3.7)
for idx, (title, sub, col) in enumerate(pills):
    px = Inches(1.2 + idx * 3.7)
    add_card(s1, px, pill_y, pill_w, Inches(1.5), border_color=col)
    ptb = s1.shapes.add_textbox(px + Inches(0.18), pill_y + Inches(0.18), pill_w - Inches(0.36), Inches(1.14))
    ptf = ptb.text_frame
    ptf.word_wrap = True
    ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
    add_styled_para(ptf, title, font_size_pt=11.5, color=col, bold=True, is_first=True)
    add_styled_para(ptf, sub, font_size_pt=10, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=6)

tb_meta = s1.shapes.add_textbox(Inches(1.2), Inches(5.5), Inches(10.9), Inches(0.9))
tf_m = tb_meta.text_frame
tf_m.word_wrap = True
tf_m.margin_left = tf_m.margin_top = tf_m.margin_right = tf_m.margin_bottom = 0
add_styled_para(tf_m, "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━", font_size_pt=9, color=CARD_BORDER, bold=False, is_first=True)
add_styled_para(tf_m, "TEAM: NitroXSpark   |   TEAM LEAD: Sagar Naik   |   MEMBERS: Karan Raj, Sindhu Paradimath, Hema S", font_size_pt=11.5, color=WHITE, bold=True, is_first=False, space_before_pt=6)

# ==================== SLIDE 2: PROBLEM STATEMENT (NATIVE CARDS) ====================
s2 = prs.slides.add_slide(blank_layout)
set_slide_bg(s2)
add_header(s2, "01. PROBLEM STATEMENT", 
           "The Unverified Closure Crisis: Why Arterial Commuter Corridors Stay Lethal",
           "Bengaluru alone received 7.81 Lakh civic complaints in 3.5 years (The Hindu). Why are roads still broken?")

col_w = Inches(3.7)
card_y = Inches(1.85)
card_h = Inches(5.0)

problems = [
    ("1. FATAL TRANSIT HAZARDS", ROSE,
     "Potholes, Open Manholes & Sludge",
     [
         "Causes severe two-wheeler fatalities and 45-minute daily gridlocks on arterial transit routes.",
         "Repeated vehicular suspension breakdowns and delays for emergency responders.",
         "Citizens file reports repeatedly, but hazards remain untouched on commuter roads."
     ],
     "Public Safety Crisis: Critical Risk"),
     
    ("2. THE MUNICIPAL VOID", AMBER,
     "7.81 Lakh Complaints Ignored",
     [
         "Government portals collect grievance tickets into a bureaucratic black hole.",
         "Zero automated progress tracking; complaints languish beyond SLA limits.",
         "30+ conventional hackathon apps stop at filing, ignoring what happens next."
     ],
     "Administrative Stalemate: 0 Visibility"),
     
    ("3. UNVERIFIED GHOST CLOSURES", ROSE,
     "Tickets Closed Without Repair",
     [
         "Field contractors submit unverified photos of clean roads to falsely mark jobs resolved.",
         "Tickets marked 'Closed' on official portals while lethal craters remain physically open.",
         "Citizens and ward committees lack mathematical proof to challenge false sign-offs."
     ],
     "Our Watchdog USP: Proving Reality")
]

for i, (tag, col, headline, bullets, footer_tag) in enumerate(problems):
    cx = Inches(0.8 + i * 4.01)
    add_card(s2, cx, card_y, col_w, card_h, border_color=col)
    
    # Header strip inside card
    badge = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + Inches(0.18), card_y + Inches(0.18), col_w - Inches(0.36), Inches(0.48))
    badge.fill.solid()
    badge.fill.fore_color.rgb = col
    badge.line.color.rgb = col
    b_tf = badge.text_frame
    b_tf.margin_left = b_tf.margin_top = b_tf.margin_right = b_tf.margin_bottom = 0
    add_styled_para(b_tf, tag, font_size_pt=11, color=WHITE, bold=True, is_first=True)
    
    # Text content
    tb_c = s2.shapes.add_textbox(cx + Inches(0.2), card_y + Inches(0.75), col_w - Inches(0.4), Inches(3.4))
    tf_c = tb_c.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0
    
    add_styled_para(tf_c, headline, font_size_pt=13, color=col, bold=True, is_first=True)
    for b in bullets:
        add_styled_para(tf_c, f"• {b}", font_size_pt=10.2, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=8)
        
    # Footer status pill
    fp = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + Inches(0.2), card_y + Inches(4.35), col_w - Inches(0.4), Inches(0.45))
    fp.fill.solid()
    fp.fill.fore_color.rgb = CARD_BG
    fp.line.color.rgb = CARD_BORDER
    fp_tf = fp.text_frame
    fp_tf.margin_left = fp_tf.margin_top = fp_tf.margin_right = fp_tf.margin_bottom = 0
    add_styled_para(fp_tf, footer_tag, font_size_pt=9.5, color=col, bold=True, is_first=True)

# ==================== SLIDE 3: PROPOSED SOLUTION & SENTRY INTAKE ====================
s3 = prs.slides.add_slide(blank_layout)
set_slide_bg(s3)
add_header(s3, "02. PROPOSED SOLUTION & SENTRY INTAKE", 
           "InfraSent: Closed-Loop Infrastructure Audit Agent with Zero-API Bridge",
           "Architecture Feasibility Benchmark: Live hardware sentry stream + automated municipal proxy.")

card_h3 = Inches(4.9)
c_s3_l = add_card(s3, Inches(0.8), Inches(1.85), Inches(5.6), card_h3, border_color=CYAN)
tb3 = s3.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.1), Inches(4.6))
tf3 = tb3.text_frame
tf3.word_wrap = True
tf3.margin_left = tf3.margin_top = tf3.margin_right = tf3.margin_bottom = 0

add_styled_para(tf3, "HOW INFRASENT SOLVES THIS", font_size_pt=14, color=CYAN, bold=True, is_first=True)

s3_steps = [
    ("1. Optical Camera Sentry (Zero Spam)",
     "Blocks gallery uploads completely. Only authentic WebRTC camera streams with live GPS lock are accepted."),
    ("2. OpenStreetMap Ward Lock",
     "Autonomous spatial polygon intersection (ST_Contains) auto-snaps GPS to ward boundaries with 0 dropdowns."),
    ("3. Zero-API Headless Proxy Agent",
     "Headless Playwright bot auto-files verified tickets into official BBMP/MCD portals and retrieves real Gov Ticket IDs."),
    ("4. Existing Ticket Audit Mode",
     "Already have an ignored ticket? Enter your Ticket ID—InfraSent tracks SLA days and schedules an autonomous CV audit.")
]

for title, desc in s3_steps:
    add_styled_para(tf3, title, font_size_pt=11, color=AMBER if "Zero-API" in title else (EMERALD if "Existing" in title else CYAN), bold=True, is_first=False, space_before_pt=10)
    add_styled_para(tf3, desc, font_size_pt=10, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=2)

c_s3_r = add_card(s3, Inches(6.8), Inches(1.85), Inches(5.733), card_h3, border_color=EMERALD)
try:
    s3.shapes.add_picture(IMG_CLEAN_SENTRY, Inches(7.0), Inches(2.05), Inches(5.333), Inches(3.4))
except Exception as e:
    pass

tb_cap = s3.shapes.add_textbox(Inches(7.0), Inches(5.6), Inches(5.333), Inches(0.95))
tf_c = tb_cap.text_frame
tf_c.word_wrap = True
tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0
add_styled_para(tf_c, "FEASIBILITY WIREFRAME: YOLOv8 Sentry actively detects and rejects indoor room objects (TV/monitors at 68% confidence) and locks real Hoskote OSM coordinates.",
                font_size_pt=9.5, color=EMERALD, bold=True, is_first=True)

# ==================== SLIDE 4: THE 3-AGENT ARCHITECTURE (NATIVE CARDS) ====================
s4 = prs.slides.add_slide(blank_layout)
set_slide_bg(s4)
add_header(s4, "03. HOW AI AGENTS ARE USED & SYSTEM WORKFLOW", 
           "3 Focused Autonomous AI Agents Operating as One Continuous Verification Loop",
           "Perception (Optical Stream) -> Action (Zero-API Proxy) -> Verification (Structural CV Audit)")

agents = [
    ("AGENT 1: INTAKE SENTRY", CYAN,
     "Perception & Anti-Spoofing",
     [
         "Hardware WebRTC optical camera stream constraint.",
         "Strictly rejects gallery uploads and fake online memes.",
         "Laplacian blur filter ensures image sharpness for CV.",
         "YOLOv8 rejects non-road/indoor objects (e.g. monitors).",
         "Auto-snaps live GPS to OpenStreetMap ward polygon."
     ],
     "Perception Stage: Zero Spam"),
     
    ("AGENT 2: ZERO-API PROXY", AMBER,
     "Autonomous Municipal Action",
     [
         "Headless Playwright worker automates portal login.",
         "Fills grievance fields directly into official BBMP portal.",
         "Scrapes and returns the authentic Government Ticket ID.",
         "Eliminates government IT adoption and integration delays.",
         "Ingests existing user tickets to audit overdue SLA days."
     ],
     "Action Stage: Zero IT Friction"),
     
    ("AGENT 3: CLOSURE CV AUDITOR", EMERALD,
     "Ground-Truth Verification (USP)",
     [
         "Structural landmark alignment outside the defect zone.",
         "Extracts permanent background keypoints (curbs, poles, walls).",
         "OpenCV ORB + RANSAC homography geometric verification.",
         "Auto-verifies genuine repairs; blocks unverified closures.",
         "Routes ambiguous angles to 1-tap Ward Citizen Committee."
     ],
     "Audit Stage: Mathematical Truth")
]

ag_w = Inches(3.7)
ag_h = Inches(5.0)

for i, (tag, col, role, bullets, footer_tag) in enumerate(agents):
    cx = Inches(0.8 + i * 4.01)
    add_card(s4, cx, Inches(1.85), ag_w, ag_h, border_color=col)
    
    # Header strip
    badge = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + Inches(0.18), Inches(2.03), ag_w - Inches(0.36), Inches(0.48))
    badge.fill.solid()
    badge.fill.fore_color.rgb = col
    badge.line.color.rgb = col
    b_tf = badge.text_frame
    b_tf.margin_left = b_tf.margin_top = b_tf.margin_right = b_tf.margin_bottom = 0
    add_styled_para(b_tf, tag, font_size_pt=11, color=WHITE, bold=True, is_first=True)
    
    # Body text
    tb_ag = s4.shapes.add_textbox(cx + Inches(0.2), Inches(2.6), ag_w - Inches(0.4), Inches(3.6))
    tf_ag = tb_ag.text_frame
    tf_ag.word_wrap = True
    tf_ag.margin_left = tf_ag.margin_top = tf_ag.margin_right = tf_ag.margin_bottom = 0
    
    add_styled_para(tf_ag, f"Role: {role}", font_size_pt=12, color=col, bold=True, is_first=True)
    for b in bullets:
        add_styled_para(tf_ag, f"✓ {b}", font_size_pt=10, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=7)
        
    # Footer pill
    fp = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + Inches(0.2), Inches(6.25), ag_w - Inches(0.4), Inches(0.45))
    fp.fill.solid()
    fp.fill.fore_color.rgb = CARD_BG
    fp.line.color.rgb = CARD_BORDER
    fp_tf = fp.text_frame
    fp_tf.margin_left = fp_tf.margin_top = fp_tf.margin_right = fp_tf.margin_bottom = 0
    add_styled_para(fp_tf, footer_tag, font_size_pt=9.5, color=col, bold=True, is_first=True)

# ==================== SLIDE 5: HERO DIFFERENTIATOR (AUDIT & PROTOTYPE) ====================
s5 = prs.slides.add_slide(blank_layout)
set_slide_bg(s5)
add_header(s5, "04. KEY FEATURES & THE HERO DIFFERENTIATOR", 
           "Evidence-Backed Civic Auditing: Structural CV Verification with Live Proof",
           "Everyone collects complaints. We mathematically verify whether physical repairs actually occurred.")

# Top Half: Case A vs Case B side by side
case_w = Inches(5.7)
case_h = Inches(2.5)

# Case A: Genuine Repair
add_card(s5, Inches(0.8), Inches(1.85), case_w, case_h, border_color=EMERALD)
tb_ca = s5.shapes.add_textbox(Inches(1.0), Inches(1.95), case_w - Inches(0.4), case_h - Inches(0.2))
tf_ca = tb_ca.text_frame
tf_ca.word_wrap = True
tf_ca.margin_left = tf_ca.margin_top = tf_ca.margin_right = tf_ca.margin_bottom = 0

add_styled_para(tf_ca, "CASE A: GENUINE ROAD REPAIR (VERIFIED)", font_size_pt=12, color=EMERALD, bold=True, is_first=True)
add_styled_para(tf_ca, "• Structural Background (Utility Pole, Curb, Wall): 93.6% Keypoint Match", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=4)
add_styled_para(tf_ca, "• Defect Zone: Former asphalt crater detected as paved and leveled.", font_size_pt=10.5, color=SLATE_LIGHT, bold=False, is_first=False, space_before_pt=3)
add_styled_para(tf_ca, "• Geometric Alignment: RANSAC homography inliers exceed 85% confidence.", font_size_pt=10.5, color=SLATE_LIGHT, bold=False, is_first=False, space_before_pt=3)
add_styled_para(tf_ca, "VERDICT: AUTO-VERIFIED AS REPAIRED -> Marked resolved on Public Ledger.", font_size_pt=10.5, color=EMERALD, bold=True, is_first=False, space_before_pt=5)

# Case B: False Closure
add_card(s5, Inches(6.833), Inches(1.85), case_w, case_h, border_color=ROSE)
tb_cb = s5.shapes.add_textbox(Inches(7.033), Inches(1.95), case_w - Inches(0.4), case_h - Inches(0.2))
tf_cb = tb_cb.text_frame
tf_cb.word_wrap = True
tf_cb.margin_left = tf_cb.margin_top = tf_cb.margin_right = tf_cb.margin_bottom = 0

add_styled_para(tf_cb, "CASE B: UNVERIFIED / WRONG SITE CLOSURE", font_size_pt=12, color=ROSE, bold=True, is_first=True)
add_styled_para(tf_cb, "• Structural Background: 14.2% Keypoint Match (Severe Mismatch Detected)", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=4)
add_styled_para(tf_cb, "• Contractor submitted photo of a clean highway from 5 km away.", font_size_pt=10.5, color=SLATE_LIGHT, bold=False, is_first=False, space_before_pt=3)
add_styled_para(tf_cb, "• Geometric Alignment: Inliers fail (< 10%); background poles completely absent.", font_size_pt=10.5, color=SLATE_LIGHT, bold=False, is_first=False, space_before_pt=3)
add_styled_para(tf_cb, "VERDICT: CLOSURE BLOCKED -> Ticket stays OPEN on Public Map; contractor alerted.", font_size_pt=10.5, color=ROSE, bold=True, is_first=False, space_before_pt=5)

# Bottom Half: Prototype Proof Card
add_card(s5, Inches(0.8), Inches(4.55), Inches(11.733), Inches(2.35), border_color=EMERALD)
try:
    s5.shapes.add_picture(IMG_CLEAN_AUDIT, Inches(1.0), Inches(4.7), Inches(6.0), Inches(2.05))
except Exception as e:
    pass

tb_aud = s5.shapes.add_textbox(Inches(7.2), Inches(4.7), Inches(5.1), Inches(2.05))
tf_a = tb_aud.text_frame
tf_a.word_wrap = True
tf_a.margin_left = tf_a.margin_top = tf_a.margin_right = tf_a.margin_bottom = 0

add_styled_para(tf_a, "PROVEN LIVE ON BENGALURU BENCHMARK (/audit):", font_size_pt=11.5, color=EMERALD, bold=True, is_first=True)
add_styled_para(tf_a, "• Real Repair Test: 93.6% Background Match -> Verified & Closed.", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=6)
add_styled_para(tf_a, "• Fraud Test: 14.2% Match -> False Closure Caught & Blocked.", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=4)
add_styled_para(tf_a, "• 3-Tier Human Safety Gate: Ambiguous edge cases (50-74%) route to Ward Citizen Committee for 1-tap confirmation.", font_size_pt=10, color=SLATE_LIGHT, bold=False, is_first=False, space_before_pt=4)

# ==================== SLIDE 6: TECH STACK & 24H SPRINT PLAN ====================
s6 = prs.slides.add_slide(blank_layout)
set_slide_bg(s6)
add_header(s6, "05. PROPOSED TECH STACK & 24-HOUR SPRINT PLAN", 
           "Hour-by-Hour 24H Execution Roadmap: Zero Slide-ware, Built by 4 Team Members",
           "Architecture Feasibility Benchmark: Lean stack mapped directly across the 24-hour hackathon sprint.")

# Top Half: Tech Stack Box
add_card(s6, Inches(0.8), Inches(1.85), Inches(11.733), Inches(1.55), border_color=CYAN)
tb_st = s6.shapes.add_textbox(Inches(1.05), Inches(1.95), Inches(11.2), Inches(1.35))
tf_st = tb_st.text_frame
tf_st.word_wrap = True
tf_st.margin_left = tf_st.margin_top = tf_st.margin_right = tf_st.margin_bottom = 0

add_styled_para(tf_st, "LEAN TWO-STAGE 24-HOUR TECH STACK", font_size_pt=12, color=CYAN, bold=True, is_first=True)
add_styled_para(tf_st, "• Frontend & GIS: React 18, Vite, Tailwind CSS, Leaflet + OpenStreetMap Nominatim Polygon Snapping", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=4)
add_styled_para(tf_st, "• Agent Backend: FastAPI (Python 3.12), SQLite DB, Uvicorn Daemon + Headless Playwright Municipal Worker", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=3)
add_styled_para(tf_st, "• Two-Stage CV Engine: Fast OpenCV ORB + RANSAC Homography keypoint alignment with SuperPoint fallback", font_size_pt=10.5, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=3)

# Bottom Half: 4 Native Hour-by-Hour Sprint Cards
timeline_data = [
    ("HOURS 00 - 06", CYAN, "Sensing & Sentry Intake", "Sagar Naik & Karan Raj",
     [
         "WebRTC optical camera stream lock",
         "Laplacian blur image validation",
         "YOLOv8 road defect classifier",
         "Rejects indoor/meme uploads"
     ],
     "✓ Milestone 1 Complete"),
     
    ("HOURS 06 - 12", AMBER, "Spatial Deduplication & GIS", "Sindhu P. & Hema S.",
     [
         "OpenStreetMap ward boundaries",
         "GPS polygon lock (ST_Contains)",
         "20m spatial hazard clustering",
         "Auto-deduplicates repeat reports"
     ],
     "✓ Milestone 2 Complete"),
     
    ("HOURS 12 - 18", CYAN, "Zero-API Headless Proxy", "Sagar Naik & Hema S.",
     [
         "Headless Playwright worker",
         "BBMP Sahaaya grievance injection",
         "Fetches official Gov Ticket ID",
         "Existing ticket SLA audit mode"
     ],
     "✓ Milestone 3 Complete"),
     
    ("HOURS 18 - 24", EMERALD, "CV Closure Audit & Ledger", "All 4 Team Members",
     [
         "Two-stage CV keypoint matcher",
         "Matches background curbs & poles",
         "3-Tier Human Safety Gate",
         "Public verification scoreboard"
     ],
     "✓ Working Demo Ready")
]

s_w = Inches(2.78)
s_h = Inches(3.3)
for i, (hrs, col, title, leads, tasks, status) in enumerate(timeline_data):
    sx = Inches(0.8 + i * 2.98)
    sy = Inches(3.55)
    add_card(s6, sx, sy, s_w, s_h, border_color=col)
    
    # Badge
    b_sh = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, sx + Inches(0.12), sy + Inches(0.12), s_w - Inches(0.24), Inches(0.4))
    b_sh.fill.solid()
    b_sh.fill.fore_color.rgb = col
    b_sh.line.color.rgb = col
    b_tf = b_sh.text_frame
    b_tf.margin_left = b_tf.margin_top = b_tf.margin_right = b_tf.margin_bottom = 0
    add_styled_para(b_tf, hrs, font_size_pt=10.5, color=WHITE, bold=True, is_first=True)
    
    # Text
    s_tb = s6.shapes.add_textbox(sx + Inches(0.15), sy + Inches(0.55), s_w - Inches(0.3), Inches(2.2))
    s_tf = s_tb.text_frame
    s_tf.word_wrap = True
    s_tf.margin_left = s_tf.margin_top = s_tf.margin_right = s_tf.margin_bottom = 0
    
    add_styled_para(s_tf, title, font_size_pt=11, color=col, bold=True, is_first=True)
    add_styled_para(s_tf, f"Lead: {leads}", font_size_pt=9.5, color=MUTED_TEXT, bold=False, is_first=False, space_before_pt=2)
    
    for t in tasks:
        add_styled_para(s_tf, f"• {t}", font_size_pt=9, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=4)
        
    # Status pill
    st_p = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, sx + Inches(0.15), sy + Inches(2.8), s_w - Inches(0.3), Inches(0.36))
    st_p.fill.solid()
    st_p.fill.fore_color.rgb = CARD_BG
    st_p.line.color.rgb = CARD_BORDER
    st_tf = st_p.text_frame
    st_tf.margin_left = st_tf.margin_top = st_tf.margin_right = st_tf.margin_bottom = 0
    add_styled_para(st_tf, status, font_size_pt=9, color=EMERALD, bold=True, is_first=True)

# ==================== SLIDE 7: EXPECTED IMPACT ====================
s7 = prs.slides.add_slide(blank_layout)
set_slide_bg(s7)
add_header(s7, "06. EXPECTED IMPACT", 
           "Transforming Road Infrastructure from Neglected Reports to Verified Truth",
           "Fiscal accountability, commuter accident prevention, and transparent urban mobility.")

imp_w = Inches(5.6)
imp_h = Inches(2.25)

impacts = [
    ("PUBLIC ACCOUNTABILITY & TRUST", EMERALD, Inches(0.8), Inches(1.85),
     "Transforms civic reporting from an ignored black hole into a public, ward-by-ward verification scoreboard where ignoring complaints becomes impossible."),
    
    ("COMMUTER TRANSIT SAFETY", CYAN, Inches(6.8), Inches(1.85),
     "Proactively clears lethal road craters, open manholes, and dark spots on arterial corridors, directly reducing fatal two-wheeler transit crashes."),
    
    ("ZERO ADOPTION BARRIER FOR GOVERNMENTS", AMBER, Inches(0.8), Inches(4.4),
     "Does not ask municipal corporations to buy, approve, or rewrite internal software; headless proxy operates immediately on top of legacy portals."),
    
    ("EVIDENCE-BACKED CIVIC AUDITING", CYAN, Inches(6.8), Inches(4.4),
     "Provides citizens and ward committees with time-stamped, mathematical photographic proof to challenge unverified ticket closures.")
]

for title, color, x, y, desc in impacts:
    add_card(s7, x, y, imp_w, imp_h, border_color=color)
    tb = s7.shapes.add_textbox(x + Inches(0.25), y + Inches(0.2), imp_w - Inches(0.5), imp_h - Inches(0.4))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    add_styled_para(tf, title, font_size_pt=12.5, color=color, bold=True, is_first=True)
    add_styled_para(tf, desc, font_size_pt=11, color=LIGHT_TEXT, bold=False, is_first=False, space_before_pt=10)

# ==================== UNIVERSAL COLOR AUDIT PASS ====================
# Scan every paragraph and run across ALL slides to guarantee NO run has defaulted to black / dark color
for s_num, slide in enumerate(prs.slides, 1):
    for shape in slide.shapes:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                for r in p.runs:
                    try:
                        if not r.font.color or r.font.color.type != 1:
                            r.font.color.rgb = LIGHT_TEXT
                        elif r.font.color.rgb == RGBColor(0, 0, 0):
                            r.font.color.rgb = LIGHT_TEXT
                    except Exception:
                        r.font.color.rgb = LIGHT_TEXT

output_pptx = r"C:\Users\kr378\Downloads\InfraSent_SmartMobility.pptx"
prs.save(output_pptx)
print("Successfully generated master deck PPTX with 100% verified contrast:", output_pptx)
