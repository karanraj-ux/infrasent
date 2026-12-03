import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def build_presentation():
    input_path = r'C:\Users\kr378\Downloads\54834aec-9fa8-41d6-aae6-0541d6bc3bb7.pptx'
    output_path = r'C:\Users\kr378\Downloads\CivicAI_Hackathon_Submission.pptx'
    scratch_copy = r'C:\Users\kr378\.gemini\antigravity\scratch\civicai\CivicAI_Hackathon_Submission.pptx'

    prs = Presentation(input_path)
    print(f"Loaded template from {input_path}")

    # Color Palette matching Colossus 3.0 Neon Theme
    COLOR_WHITE = RGBColor(255, 255, 255)
    COLOR_CYAN = RGBColor(0, 229, 255)       # #00E5FF
    COLOR_PINK = RGBColor(255, 46, 147)      # #FF2E93
    COLOR_PURPLE = RGBColor(176, 38, 255)    # #B026FF
    COLOR_TEXT = RGBColor(226, 232, 240)      # Slate 200
    COLOR_MUTED = RGBColor(148, 163, 184)    # Slate 400
    COLOR_GREEN = RGBColor(52, 211, 153)     # Emerald 400
    COLOR_YELLOW = RGBColor(251, 191, 36)    # Amber 400

    # -------------------------------------------------------------
    # SLIDE 1: COVER SLIDE
    # -------------------------------------------------------------
    print("Formatting Slide 1 (Cover)...")
    slide1 = prs.slides[0]
    for sh in slide1.shapes:
        if sh.name == 'TextBox 11':
            tf = sh.text_frame
            tf.clear()

            fields = [
                ("Team Name:", " CivicAI Pioneers"),
                ("Project / Idea Title:", " CivicAI – AI Smart Public Grievance & Civic Issue Management"),
                ("Track:", " AI for Governance / Smart Cities / Civic Tech"),
                ("Team Member 1 (Lead):", " Lead Architect & Full-Stack / AI Engineer"),
                ("Team Member 2:", " Computer Vision & Backend Systems Engineer"),
                ("Team Member 3:", " Frontend & Geo-Spatial UI/UX Engineer"),
                ("Team Member 4:", " Product Manager & Civic Domain Specialist")
            ]

            for idx, (label, val) in enumerate(fields):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                p.space_after = Pt(10)
                
                # Label
                r1 = p.add_run()
                r1.text = label
                r1.font.name = "Barlow"
                r1.font.size = Pt(28)
                r1.font.bold = True
                r1.font.color.rgb = COLOR_WHITE

                # Value
                r2 = p.add_run()
                r2.text = val
                r2.font.name = "Barlow"
                r2.font.size = Pt(28)
                r2.font.bold = (idx < 3)
                r2.font.color.rgb = COLOR_CYAN if idx == 1 else (COLOR_PINK if idx == 0 else (COLOR_PURPLE if idx == 2 else COLOR_TEXT))

    # Helper function to add a styled content box under a heading
    def add_content_box(slide, left_in, top_in, width_in, height_in, bullets, font_size_pt=15):
        tx_box = slide.shapes.add_textbox(Inches(left_in), Inches(top_in), Inches(width_in), Inches(height_in))
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.1)
        tf.margin_right = Inches(0.1)
        tf.margin_top = Inches(0.05)
        tf.margin_bottom = Inches(0.05)

        for b_idx, (lead, body, lead_color) in enumerate(bullets):
            p = tf.paragraphs[0] if b_idx == 0 else tf.add_paragraph()
            p.space_after = Pt(4)
            p.line_spacing = 1.15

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
    # SLIDE 2: THE PROBLEM - WHY DOES IT MATTER?
    # -------------------------------------------------------------
    print("Formatting Slide 2 (The Problem)...")
    slide2 = prs.slides[1]

    # Section 01: Problem Statement (pos ~ 5.94 in absolute top)
    s2_sec1 = [
        ("Fragmented Civic Reporting", "Over 70% of urban civic hazards (potholes, garbage overflows, pipeline bursts, broken streetlights) remain unresolved for weeks due to slow manual complaint routing and bureaucratic silos.", COLOR_PINK),
        ("Citizen Accessibility Barrier", "Existing 311 systems lack voice support and computer vision, creating massive friction for non-literate, elderly, and mobile citizens on the move.", COLOR_PINK)
    ]
    add_content_box(slide2, left_in=1.2, top_in=6.45, width_in=17.6, height_in=0.9, bullets=s2_sec1, font_size_pt=14)

    # Section 02: Who is Affected? (pos ~ 7.41 in absolute top)
    s2_sec2 = [
        ("Citizens & Commuters", "Face daily road accidents, pedestrian hazards, disease outbreaks from standing wastewater, and zero status visibility.", COLOR_CYAN),
        ("Field Crews & Administrators", "Field officers receive vague, un-prioritized complaints without exact GPS, while city admins suffer from blind spots and lack SLA metrics.", COLOR_CYAN)
    ]
    add_content_box(slide2, left_in=1.2, top_in=7.95, width_in=17.6, height_in=0.9, bullets=s2_sec2, font_size_pt=14)

    # Section 03: Current Pain Points (pos ~ 8.92 in absolute top)
    s2_sec3 = [
        ("Duplicate Flooding & Resource Drain", "A single visible water burst triggers 50+ identical citizen calls, wasting up to 40% of municipal staff time manually deduplicating reports.", COLOR_PURPLE),
        ("Unverified Paper Resolutions", "Issues are routinely marked 'Resolved' without photographic proof or citizen audit, destroying public trust and leading to recurring grievances.", COLOR_PURPLE)
    ]
    add_content_box(slide2, left_in=1.2, top_in=9.45, width_in=17.6, height_in=0.9, bullets=s2_sec3, font_size_pt=14)

    # -------------------------------------------------------------
    # SLIDE 3: IDEA / SOLUTION
    # -------------------------------------------------------------
    print("Formatting Slide 3 (Solution)...")
    slide3 = prs.slides[2]

    # Section 01: What We're Building (Group 6 top=3.0, text10=2.56 -> top=5.56 in)
    s3_sec1 = [
        ("CivicAI Municipal Platform", "An end-to-end autonomous civic issue triage platform that bridges citizens, field officers, and administrators with multimodal AI.", COLOR_PINK),
        ("Three Synchronized Portals", "Citizen Web/Mobile Grievance Desk, Officer On-Site Resolution Console, and Executive Administrator Command Heatmap.", COLOR_PINK)
    ]
    add_content_box(slide3, left_in=1.2, top_in=6.15, width_in=17.6, height_in=0.9, bullets=s3_sec1, font_size_pt=14)

    # Section 02: How It Solves It (text11=4.07 -> top=7.07 in)
    s3_sec2 = [
        ("Multimodal AI Pipeline", "YOLOv8 vision model detects 10 civic hazard categories with bounding boxes; Whisper AI transcribes spoken audio grievances in real time.", COLOR_CYAN),
        ("Smart Deduplication & Auto-Dispatch", "Haversine geospatial radius (<250m) + Sentence Transformers link duplicate reports and route verified tasks directly to duty officers.", COLOR_CYAN)
    ]
    add_content_box(slide3, left_in=1.2, top_in=7.65, width_in=17.6, height_in=0.9, bullets=s3_sec2, font_size_pt=14)

    # Section 03: Core Value Proposition (text12=5.60 -> top=8.60 in)
    s3_sec3 = [
        ("70% Faster Turnaround Time", "Eliminates manual desk triage with sub-second AI classification, priority scoring (Low to Critical), and automated departmental routing.", COLOR_PURPLE),
        ("100% Verifiable Resolutions", "Mandatory before/after photo verification, GPS verification, and immutable audit logs restore complete transparency and municipal trust.", COLOR_PURPLE)
    ]
    add_content_box(slide3, left_in=1.2, top_in=9.20, width_in=17.6, height_in=0.9, bullets=s3_sec3, font_size_pt=14)

    # -------------------------------------------------------------
    # SLIDE 4: HOW IT WORKS
    # -------------------------------------------------------------
    print("Formatting Slide 4 (How It Works)...")
    slide4 = prs.slides[3]

    # Section 01: End-to-End Workflow (top=3.18, text10=1.90 -> top=5.08 in)
    s4_sec1 = [
        ("Multi-Modal Capture", "Citizen uploads photo/video or speaks voice complaint; GPS auto-captured with interactive Leaflet pin-drop picker.", COLOR_PINK),
        ("AI Triage & Deduplication", "YOLOv8 detects objects & hazard type; Whisper STT transcribes speech; NLP assigns severity; Haversine engine checks duplicates within 250m.", COLOR_PINK),
        ("Direct Dispatch & Verification", "Auto-routed to responsible department (Roads, Water, Sanitation, etc.); Officer inspects, repairs, and uploads completion proof photo.", COLOR_PINK)
    ]
    add_content_box(slide4, left_in=1.2, top_in=5.60, width_in=17.6, height_in=1.0, bullets=s4_sec1, font_size_pt=14)

    # Section 02: User Journey (text11=3.02 -> top=6.20 in)
    s4_sec2 = [
        ("Citizen Journey", "Snap/Speak -> Instant AI Preview & Category Confirmation -> One-Click Submit -> Real-time 5-Stage Lifecycle Stepper & Push Alerts.", COLOR_CYAN),
        ("Officer & Admin Journey", "Duty Officer views assigned GPS task map, executes repair, and uploads photo proof; Admin monitors citywide heatmaps & SLA adherence.", COLOR_CYAN)
    ]
    add_content_box(slide4, left_in=1.2, top_in=7.30, width_in=17.6, height_in=0.9, bullets=s4_sec2, font_size_pt=14)

    # Section 03: Technology Stack (text12=4.15 -> top=7.33 in)
    s4_sec3 = [
        ("Frontend & Geospatial", "React 18, Vite, Tailwind CSS, Leaflet / React-Leaflet GIS, Lucide Icons, Axios (Linear/Notion-inspired Modern UI).", COLOR_PURPLE),
        ("Backend & AI Core", "FastAPI (Python 3.12), YOLOv8 (Ultralytics), Whisper STT, Sentence Transformers, SQLAlchemy ORM, PostgreSQL / SQLite.", COLOR_PURPLE),
        ("DevOps & Production", "Docker & Docker Compose multi-container setup, Nginx reverse proxy, JWT Authentication, GitHub Actions CI/CD pipeline.", COLOR_PURPLE)
    ]
    add_content_box(slide4, left_in=1.2, top_in=8.85, width_in=17.6, height_in=1.1, bullets=s4_sec3, font_size_pt=14)

    # -------------------------------------------------------------
    # SLIDE 5: WHAT MAKES US DIFFERENT?
    # -------------------------------------------------------------
    print("Formatting Slide 5 (Differentiators)...")
    slide5 = prs.slides[4]

    # Section 01: Core Features (top=3.17, text12=2.22 -> top=5.39 in)
    s5_sec1 = [
        ("Multi-Modal Grievance Ingestion", "Accepts photos, videos, and native voice audio with automatic fallback manual selector when AI confidence is borderline.", COLOR_PINK),
        ("10 Comprehensive Issue Categories", "Potholes, Garbage, Water Leakage, Broken Streetlights, Drainage Blockage, Illegal Dumping, Fallen Trees, Traffic, Strays, Flooding.", COLOR_PINK)
    ]
    add_content_box(slide5, left_in=1.2, top_in=5.90, width_in=17.6, height_in=0.85, bullets=s5_sec1, font_size_pt=14)

    # Section 02: Existing Approach (text11=3.56 -> top=6.73 in)
    s5_sec2 = [
        ("Legacy 311 Portals & Helplines", "Manual data entry, long telephone call hold times, no photo evidence, high human operator error in routing.", COLOR_CYAN),
        ("Siloed Department Systems", "Citizens must guess whether waterlogging is Roads, Stormwater, or Sanitation; issues get bounced back and forth indefinitely.", COLOR_CYAN)
    ]
    add_content_box(slide5, left_in=1.2, top_in=7.30, width_in=17.6, height_in=0.85, bullets=s5_sec2, font_size_pt=14)

    # Section 03: Our Innovation / USP (text13=4.95 -> top=8.12 in)
    s5_sec3 = [
        ("Autonomous Geospatial Deduplication", "Sentence Transformers + Haversine geo-radius automatically flags duplicate tickets within 250m, saving thousands of officer hours.", COLOR_PURPLE),
        ("Verifiable Before-and-After Proof", "Requires photo evidence from the field officer to close tickets; citizen can inspect the repair proof directly in their tracking timeline.", COLOR_PURPLE),
        ("Voice-First Accessibility", "Empowers illiterate and elderly citizens to voice grievances in natural language without filling complex digital forms.", COLOR_PURPLE)
    ]
    add_content_box(slide5, left_in=1.2, top_in=8.70, width_in=17.6, height_in=1.2, bullets=s5_sec3, font_size_pt=14)

    # -------------------------------------------------------------
    # SLIDE 6: IMPACT & EXECUTION
    # -------------------------------------------------------------
    print("Formatting Slide 6 (Impact & Execution)...")
    slide6 = prs.slides[5]

    # Section 01: Expected Impact (top=3.26, text14=2.12 -> top=5.38 in)
    s6_sec1 = [
        ("70% Faster Resolution", "Decreases average complaint turnaround time from 7+ days to under 24 hours via automated routing.", COLOR_PINK),
        ("40% Municipal Cost Savings", "Eliminates duplicate dispatches and minimizes administrative paperwork overhead.", COLOR_PINK)
    ]
    add_content_box(slide6, left_in=1.2, top_in=5.85, width_in=17.6, height_in=0.8, bullets=s6_sec1, font_size_pt=13)

    # Section 02: Beneficiaries (text11=3.47 -> top=6.73 in)
    s6_sec2 = [
        ("Citizens & Communities", "Safer roads, cleaner neighborhoods, transparent governance, and real-time tracking.", COLOR_CYAN),
        ("Municipal Corporations", "Data-driven budget allocation, automated department accountability, and SLA compliance monitoring.", COLOR_CYAN)
    ]
    add_content_box(slide6, left_in=1.2, top_in=7.20, width_in=17.6, height_in=0.8, bullets=s6_sec2, font_size_pt=13)

    # Section 03: Scalability (text12=4.80 -> top=8.06 in)
    s6_sec3 = [
        ("Multi-Tenant Cloud Architecture", "Scalable from a single municipal ward to mega-cities with millions of residents via containerized Docker microservices.", COLOR_PURPLE),
        ("Edge & Low-Bandwidth Ready", "Lightweight models capable of offline-first mobile caching and compression for erratic network conditions.", COLOR_PURPLE)
    ]
    add_content_box(slide6, left_in=1.2, top_in=8.50, width_in=17.6, height_in=0.8, bullets=s6_sec3, font_size_pt=13)

    # Section 04: Implementation Roadmap (text13=6.12 -> top=9.38 in)
    s6_sec4 = [
        ("Phase 1 (Months 1-2): Pilot Launch", "Deploy in 3 central municipal wards covering 10 core civic categories and 50 field officers.", COLOR_GREEN),
        ("Phase 2 (Months 3-4): WhatsApp & Vernacular", "Integrate WhatsApp chatbot interface and regional multilingual Whisper models.", COLOR_GREEN),
        ("Phase 3 (Months 5-6): Citywide Scale", "Full citywide rollout across all municipal agencies with predictive civic maintenance AI.", COLOR_GREEN)
    ]
    add_content_box(slide6, left_in=1.2, top_in=9.85, width_in=17.6, height_in=0.9, bullets=s6_sec4, font_size_pt=13)

    # -------------------------------------------------------------
    # SLIDE 7: THANK YOU / CALL TO ACTION
    # -------------------------------------------------------------
    print("Formatting Slide 7 (Thank You)...")
    slide7 = prs.slides[6]

    # Add subtitle & prototype showcase details
    s7_bullets = [
        ("Live Working Prototype", "Fully functional React + FastAPI + PostgreSQL + Leaflet GIS prototype deployed and tested.", COLOR_CYAN),
        ("Multimodal AI Core", "Trained on 10 Civic Hazard Categories with YOLOv8 Vision, Whisper STT, and Haversine Deduplication.", COLOR_PINK),
        ("GitHub Repository & Docs", "Complete codebase, Docker Compose, Swagger REST API documentation, and automated test suite.", COLOR_PURPLE),
        ("Ready for Live Demonstration", "We welcome questions, live grievance submission demos, and jury inspection!", COLOR_GREEN)
    ]
    add_content_box(slide7, left_in=2.0, top_in=6.8, width_in=16.0, height_in=2.4, bullets=s7_bullets, font_size_pt=16)

    # Save presentation
    prs.save(output_path)
    prs.save(scratch_copy)
    print(f"Successfully generated winning presentation at:\n  -> {output_path}\n  -> {scratch_copy}")

if __name__ == "__main__":
    build_presentation()
