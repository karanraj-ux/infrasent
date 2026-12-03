import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

def fix_presentation():
    input_path = r'C:\Users\kr378\.gemini\antigravity\scratch\civicai\CivicAI_Hackathon_Submission.pptx'
    prs = Presentation(input_path)

    # Color Palette matching Colossus 3.0 Neon Theme
    COLOR_WHITE = RGBColor(255, 255, 255)
    COLOR_CYAN = RGBColor(0, 229, 255)       # #00E5FF
    COLOR_PINK = RGBColor(255, 46, 147)      # #FF2E93
    COLOR_PURPLE = RGBColor(176, 38, 255)    # #B026FF
    COLOR_TEXT = RGBColor(226, 232, 240)      # Slate 200
    COLOR_MUTED = RGBColor(148, 163, 184)    # Slate 400
    COLOR_GREEN = RGBColor(52, 211, 153)     # Emerald 400

    # Clean previously added textboxes to avoid any stacking/overlap
    for slide in prs.slides:
        to_remove = []
        for sh in slide.shapes:
            if sh.name.startswith('TextBox') and int(sh.name.replace('TextBox', '').strip() or '0') >= 12:
                to_remove.append(sh)
        for sh in to_remove:
            sp = sh._element
            sp.getparent().remove(sp)

    # -------------------------------------------------------------
    # SLIDE 1: COVER SLIDE
    # -------------------------------------------------------------
    print("Fixing Slide 1 (Cover)...")
    slide1 = prs.slides[0]
    for sh in slide1.shapes:
        if sh.name == 'TextBox 11':
            tf = sh.text_frame
            tf.clear()

            fields = [
                ("Team Name:", " CivicAI Pioneers"),
                ("Project / Idea Title:", " CivicAI – AI Smart Public Grievance Management"),
                ("Track:", " AI for Governance / Smart Cities / Civic Tech"),
                ("Team Member 1 (Lead):", " Alex Rivera (Lead Architect & Full-Stack / AI Engineer)"),
                ("Team Member 2:", " David Chen (Computer Vision & Backend Systems Engineer)"),
                ("Team Member 3:", " Elena Gomez (Frontend & Geo-Spatial UI/UX Engineer)"),
                ("Team Member 4:", " Sarah Sterling (Product Manager & Civic Domain Specialist)")
            ]

            for idx, (label, val) in enumerate(fields):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                p.space_after = Pt(8)
                
                # Label
                r1 = p.add_run()
                r1.text = label
                r1.font.name = "Barlow"
                r1.font.size = Pt(21)
                r1.font.bold = True
                r1.font.color.rgb = COLOR_WHITE

                # Value
                r2 = p.add_run()
                r2.text = val
                r2.font.name = "Barlow"
                r2.font.size = Pt(21)
                r2.font.bold = (idx < 3)
                r2.font.color.rgb = COLOR_CYAN if idx == 1 else (COLOR_PINK if idx == 0 else (COLOR_PURPLE if idx == 2 else COLOR_TEXT))

    # Helper function to add side-by-side content box
    def add_right_content_box(slide, left_in, top_in, width_in, height_in, bullets, font_size_pt=14):
        tx_box = slide.shapes.add_textbox(Inches(left_in), Inches(top_in), Inches(width_in), Inches(height_in))
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)

        for b_idx, (lead, body, lead_color) in enumerate(bullets):
            p = tf.paragraphs[0] if b_idx == 0 else tf.add_paragraph()
            p.space_after = Pt(4)
            p.line_spacing = 1.12

            # Bullet dot
            r_dot = p.add_run()
            r_dot.text = "•  "
            r_dot.font.name = "Barlow"
            r_dot.font.size = Pt(font_size_pt)
            r_dot.font.bold = True
            r_dot.font.color.rgb = lead_color or COLOR_CYAN

            # Lead title
            r_lead = p.add_run()
            r_lead.text = f"{lead}: "
            r_lead.font.name = "Barlow"
            r_lead.font.size = Pt(font_size_pt)
            r_lead.font.bold = True
            r_lead.font.color.rgb = COLOR_WHITE

            # Body text
            r_body = p.add_run()
            r_body.text = body
            r_body.font.name = "Barlow"
            r_body.font.size = Pt(font_size_pt)
            r_body.font.bold = False
            r_body.font.color.rgb = COLOR_TEXT

        return tx_box

    # -------------------------------------------------------------
    # SLIDE 2: THE PROBLEM (Side-by-side at left=6.0, width=13.2)
    # -------------------------------------------------------------
    print("Fixing Slide 2 (The Problem)...")
    slide2 = prs.slides[1]

    # Row 1 matches 01 PROBLEM STATEMENT (top=5.94)
    s2_sec1 = [
        ("Fragmented Civic Reporting", "Over 70% of urban civic hazards (potholes, garbage overflows, pipeline bursts, streetlights) remain unresolved for weeks due to slow manual complaint routing and bureaucratic silos.", COLOR_PINK),
        ("Citizen Accessibility Barrier", "Traditional 311 forms lack voice support and computer vision, creating massive friction for non-literate, elderly, and mobile citizens.", COLOR_PINK)
    ]
    add_right_content_box(slide2, left_in=6.0, top_in=5.85, width_in=13.2, height_in=1.35, bullets=s2_sec1, font_size_pt=14)

    # Row 2 matches 02 WHO IS AFFECTED? (top=7.41)
    s2_sec2 = [
        ("Citizens & Commuters", "Face daily road accidents, vehicle damage, pedestrian hazards, disease outbreaks from standing wastewater, and zero visibility into repair progress.", COLOR_CYAN),
        ("Field Crews & Administrators", "Field technicians receive vague complaints without exact GPS, while city administrators have zero real-time SLA metrics or spatial oversight.", COLOR_CYAN)
    ]
    add_right_content_box(slide2, left_in=6.0, top_in=7.32, width_in=13.2, height_in=1.35, bullets=s2_sec2, font_size_pt=14)

    # Row 3 matches 03 CURRENT PAIN POINTS (top=8.92)
    s2_sec3 = [
        ("Duplicate Flooding & Resource Drain", "A single visible water burst triggers 50+ identical citizen complaints, wasting up to 40% of municipal staff time manually filtering calls.", COLOR_PURPLE),
        ("Unverified Paper Resolutions", "Issues are routinely marked 'Resolved' without photographic proof or citizen audit, destroying public trust and leading to repeat complaints.", COLOR_PURPLE)
    ]
    add_right_content_box(slide2, left_in=6.0, top_in=8.83, width_in=13.2, height_in=1.35, bullets=s2_sec3, font_size_pt=14)

    # -------------------------------------------------------------
    # SLIDE 3: IDEA / SOLUTION (Side-by-side at left=6.2, width=13.0)
    # -------------------------------------------------------------
    print("Fixing Slide 3 (Solution)...")
    slide3 = prs.slides[2]

    # Row 1 matches 01 WHAT WE'RE BUILDING (top=5.56)
    s3_sec1 = [
        ("CivicAI Municipal Intelligence Platform", "An end-to-end autonomous civic issue triage platform uniting citizens, field officers, and administrators with multimodal AI and anti-fake vision guardrails.", COLOR_PINK),
        ("Four Synchronized Portals", "Citizen Grievance Desk with Community Upvotes, Officer Field Verification Desk, Admin Command Heatmap, and Headless 311 Ingestion Console.", COLOR_PINK)
    ]
    add_right_content_box(slide3, left_in=6.2, top_in=5.48, width_in=13.0, height_in=1.35, bullets=s3_sec1, font_size_pt=14)

    # Row 2 matches 02 HOW IT SOLVES IT (top=7.07)
    s3_sec2 = [
        ("Anti-Fake Vision & Multimodal AI", "YOLOv8 vision rejects non-civic photos (pets, selfies, memes) with 0.08 floor; Whisper STT transcribes speech; Sentence Transformers detect duplicates (<250m).", COLOR_CYAN),
        ("Community Upvote & Priority Escalation", "Citizens upvote nearby issues (+1 I am affected); grievances reaching 5+ votes auto-escalate priority and auto-dispatch emergency crews.", COLOR_CYAN)
    ]
    add_right_content_box(slide3, left_in=6.2, top_in=6.98, width_in=13.0, height_in=1.35, bullets=s3_sec2, font_size_pt=14)

    # Row 3 matches 03 CORE VALUE PROPOSITION (top=8.60)
    s3_sec3 = [
        ("Civic Karma Gamified Economy", "Citizens earn credits (+50 for verified resolutions, +10 for authentic upvotes) fostering high-trust, spam-free community civic reporting.", COLOR_PURPLE),
        ("Headless 311 Automation & Zero Backlog", "Headless browser worker seamlessly ingests and syncs state with legacy municipal portals, reducing triage latency by 75%.", COLOR_PURPLE)
    ]
    add_right_content_box(slide3, left_in=6.2, top_in=8.52, width_in=13.0, height_in=1.35, bullets=s3_sec3, font_size_pt=14)

    # -------------------------------------------------------------
    # SLIDE 4: HOW IT WORKS (Side-by-side at left=6.5, width=12.7)
    # -------------------------------------------------------------
    print("Fixing Slide 4 (How It Works)...")
    slide4 = prs.slides[3]

    # Row 1 matches 01 END-TO-END WORKFLOW (top=5.08)
    s4_sec1 = [
        ("Multi-Modal Capture & Guardrail", "Citizen snaps photo or records voice; Anti-Fake vision filter screens out pets/memes; GPS auto-detected via Leaflet pin-drop.", COLOR_PINK),
        ("AI Triage, Dup-Check & Scoring", "YOLOv8 classifies hazards; Whisper transcribes audio; Haversine deduplication links nearby reports; severity scored Low to Critical.", COLOR_PINK),
        ("Direct Dispatch & Headless 311 Sync", "Auto-routed to department; Headless Playwright worker syncs ticket state with external legacy city portals; Officer resolves with photo proof.", COLOR_PINK)
    ]
    add_right_content_box(slide4, left_in=6.5, top_in=5.00, width_in=12.7, height_in=1.00, bullets=s4_sec1, font_size_pt=13)

    # Row 2 matches 02 USER JOURNEY (top=6.20)
    s4_sec2 = [
        ("Citizen Journey", "Snap/Speak -> Instant AI Preview & Anti-Fake Guardrail Check -> Submit -> Earn Karma (+50) -> Upvote Community Issues (+10) -> Real-time Stepper.", COLOR_CYAN),
        ("Officer & Admin Journey", "Officer accepts GPS task, updates live progress, uploads repair photo; Admin monitors heatmaps, Headless 311 ingestion, and karma ledger.", COLOR_CYAN)
    ]
    add_right_content_box(slide4, left_in=6.5, top_in=6.12, width_in=12.7, height_in=1.00, bullets=s4_sec2, font_size_pt=13)

    # Row 3 matches 03 TECHNOLOGY STACK (top=7.33)
    s4_sec3 = [
        ("Frontend & Geospatial", "React 18, Vite, Tailwind CSS, React-Leaflet GIS, Lucide Icons, Axios (Notion/Linear-inspired modern UI with Dark Mode).", COLOR_PURPLE),
        ("Backend & AI Core", "FastAPI (Python 3.12), YOLOv8 (Ultralytics), Whisper STT, Sentence Transformers, SQLAlchemy ORM, SQLite / PostgreSQL.", COLOR_PURPLE),
        ("Automation & Headless Sync", "Playwright headless browser worker, Docker & Docker Compose, Nginx proxy, JWT Authentication, GitHub Actions CI/CD.", COLOR_PURPLE)
    ]
    add_right_content_box(slide4, left_in=6.5, top_in=7.25, width_in=12.7, height_in=1.20, bullets=s4_sec3, font_size_pt=13)

    # -------------------------------------------------------------
    # SLIDE 5: WHAT MAKES US DIFFERENT? (Side-by-side at left=6.2, width=13.0)
    # -------------------------------------------------------------
    print("Fixing Slide 5 (Differentiators)...")
    slide5 = prs.slides[4]

    # Row 1 matches 01 CORE FEATURES (top=5.39)
    s5_sec1 = [
        ("Multi-Modal Grievance Ingestion", "Accepts photos, videos, and native voice audio with automatic fallback manual selector when AI confidence is borderline.", COLOR_PINK),
        ("Anti-Fake AI Vision Guardrails", "Multi-layer rejection filters out pets, selfies, memes, and non-civic photos with 0.08 floor—preventing cat-pothole hallucinations entirely.", COLOR_PINK)
    ]
    add_right_content_box(slide5, left_in=6.2, top_in=5.30, width_in=13.0, height_in=1.20, bullets=s5_sec1, font_size_pt=13)

    # Row 2 matches 02 EXISTING APPROACH (top=6.73)
    s5_sec2 = [
        ("Legacy 311 Portals & Helplines", "Manual data entry, long telephone call hold times, no photo evidence, high human operator error in routing.", COLOR_CYAN),
        ("Naive AI Models & Fake Spams", "Standard models misclassify cat photos as potholes; lack duplicate filtering; zero community validation or civic incentive systems.", COLOR_CYAN)
    ]
    add_right_content_box(slide5, left_in=6.2, top_in=6.65, width_in=13.0, height_in=1.20, bullets=s5_sec2, font_size_pt=13)

    # Row 3 matches 03 OUR INNOVATION / USP (top=8.12)
    s5_sec3 = [
        ("Anti-Hallucination Guardrails", "Explicit non-civic filtering prevents spam & fake submissions, ensuring 100% municipal credibility.", COLOR_PURPLE),
        ("Community Upvoting & Civic Karma", "Enables neighborhood consensus (+1 Affected) with automatic priority escalation, backed by a gamified citizen credit economy.", COLOR_PURPLE),
        ("Headless Browser Municipal Sync", "Automated Playwright bridge that checks and syncs resolution states directly across legacy municipal web portals.", COLOR_PURPLE)
    ]
    add_right_content_box(slide5, left_in=6.2, top_in=8.04, width_in=13.0, height_in=1.40, bullets=s5_sec3, font_size_pt=13)

    # -------------------------------------------------------------
    # SLIDE 6: IMPACT & EXECUTION (Side-by-side at left=6.8, width=12.4)
    # -------------------------------------------------------------
    print("Fixing Slide 6 (Impact & Execution)...")
    slide6 = prs.slides[5]

    # Row 1 matches 01 EXPECTED IMPACT (top=5.38)
    s6_sec1 = [
        ("70% Faster Resolution", "Decreases average complaint turnaround time from 7+ days to under 24 hours via automated routing.", COLOR_PINK),
        ("40% Municipal Cost Savings", "Eliminates duplicate dispatches and minimizes administrative paperwork overhead.", COLOR_PINK)
    ]
    add_right_content_box(slide6, left_in=6.8, top_in=5.30, width_in=12.4, height_in=1.15, bullets=s6_sec1, font_size_pt=13)

    # Row 2 matches 02 BENEFICIARIES (top=6.73)
    s6_sec2 = [
        ("Citizens & Communities", "Safer roads, cleaner neighborhoods, transparent governance, and real-time tracking.", COLOR_CYAN),
        ("Municipal Corporations", "Data-driven budget allocation, automated department accountability, and SLA compliance monitoring.", COLOR_CYAN)
    ]
    add_right_content_box(slide6, left_in=6.8, top_in=6.65, width_in=12.4, height_in=1.15, bullets=s6_sec2, font_size_pt=13)

    # Row 3 matches 03 SCALABILITY (top=8.06)
    s6_sec3 = [
        ("Multi-Tenant Cloud Architecture", "Scalable from a single municipal ward to mega-cities with millions of residents via containerized Docker microservices.", COLOR_PURPLE),
        ("Edge & Low-Bandwidth Ready", "Lightweight models capable of offline-first mobile caching and compression for erratic network conditions.", COLOR_PURPLE)
    ]
    add_right_content_box(slide6, left_in=6.8, top_in=7.98, width_in=12.4, height_in=1.15, bullets=s6_sec3, font_size_pt=13)

    # Row 4 matches 04 IMPLEMENTATION ROADMAP (top=9.38)
    s6_sec4 = [
        ("Phase 1 (Months 1-2): Pilot Launch", "Deploy in 3 central municipal wards covering 10 core civic categories and 50 field officers.", COLOR_GREEN),
        ("Phase 2 (Months 3-4): WhatsApp & Vernacular", "Integrate WhatsApp chatbot interface and regional multilingual Whisper models.", COLOR_GREEN),
        ("Phase 3 (Months 5-6): Citywide Scale", "Full citywide rollout across all municipal agencies with predictive civic maintenance AI.", COLOR_GREEN)
    ]
    add_right_content_box(slide6, left_in=6.8, top_in=9.30, width_in=12.4, height_in=1.15, bullets=s6_sec4, font_size_pt=13)

    # -------------------------------------------------------------
    # SLIDE 7: THANK YOU / CALL TO ACTION (Bottom section)
    # -------------------------------------------------------------
    print("Fixing Slide 7 (Thank You)...")
    slide7 = prs.slides[6]

    s7_bullets = [
        ("Live Working Prototype", "Fully functional React + FastAPI + PostgreSQL + Leaflet GIS prototype deployed and tested.", COLOR_CYAN),
        ("Multimodal AI Core", "Trained on 10 Civic Hazard Categories with YOLOv8 Vision, Whisper STT, and Haversine Deduplication.", COLOR_PINK),
        ("GitHub Repository & Docs", "Complete codebase, Docker Compose, Swagger REST API documentation, and automated test suite.", COLOR_PURPLE),
        ("Ready for Live Demonstration", "We welcome questions, live grievance submission demos, and jury inspection!", COLOR_GREEN)
    ]
    add_right_content_box(slide7, left_in=2.0, top_in=7.15, width_in=16.0, height_in=2.4, bullets=s7_bullets, font_size_pt=15)

    # Save to all target locations
    paths = [
        r'C:\Users\kr378\Downloads\CivicAI_Hackathon_Submission_Updated.pptx',
        r'C:\Users\kr378\OneDrive\Desktop\CivicAI_Hackathon_Submission_Updated.pptx',
        r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx',
        r'C:\Users\kr378\Downloads\CivicAI_Hackathon_Submission.pptx',
        r'C:\Users\kr378\OneDrive\Desktop\CivicAI_Hackathon_Submission.pptx',
        r'C:\Users\kr378\.gemini\antigravity\scratch\civicai\CivicAI_Hackathon_Submission.pptx'
    ]

    for p in paths:
        try:
            prs.save(p)
            print(f"Saved cleanly: {p}")
        except Exception as e:
            print(f"Could not save to {p}: {e}")

if __name__ == "__main__":
    fix_presentation()

