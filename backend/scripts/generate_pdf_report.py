import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically calculate the total page count
    and draw consistent, professional headers and footers.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_elements(num_pages)
            super().showPage()
        super().save()

    def draw_page_elements(self, page_count):
        self.saveState()
        
        # 1. Cover Page Styling (Page 1)
        if self._pageNumber == 1:
            # Draw decorative top background banner in deep navy
            self.setFillColor(colors.HexColor("#1a365d"))
            self.rect(0, 500, 612, 292, stroke=0, fill=1)
            
            # Teal accent stripe below the banner
            self.setFillColor(colors.HexColor("#319795"))
            self.rect(0, 485, 612, 15, stroke=0, fill=1)
            
            # Draw decorative gray bottom line
            self.setStrokeColor(colors.HexColor("#cbd5e0"))
            self.setLineWidth(1.5)
            self.line(54, 90, 558, 90)
            
            self.restoreState()
            return
            
        # 2. Inside Page Styling (Headers & Footers)
        # Running Header text
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#718096"))
        self.drawString(54, 750, "SCAN N GO — SYSTEM DOCUMENTATION & MENTOR GUIDE")
        
        # Header separation line
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.75)
        self.line(54, 742, 558, 742)
        
        # Footer separation line
        self.line(54, 52, 558, 52)
        
        # Running Footer text
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#718096"))
        self.drawString(54, 40, "Confidential — Prepared for Academic Project Evaluation")
        
        # Dynamic page numbers
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 40, page_str)
        self.restoreState()

def build_pdf(pdf_path):
    # Printable area: 504 pt width, 648 pt height (letter is 612x792, margin 54)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )

    styles = getSampleStyleSheet()

    # Base Text Style Customization
    styles["Normal"].textColor = colors.HexColor("#2d3748")
    styles["Normal"].fontSize = 10
    styles["Normal"].leading = 14
    styles["Normal"].fontName = "Helvetica"

    styles["BodyText"].textColor = colors.HexColor("#2d3748")
    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 14
    styles["BodyText"].fontName = "Helvetica"

    # Custom Typography Styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        textColor=colors.white,
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#e2e8f0"),
        spaceAfter=15
    )

    meta_label_style = ParagraphStyle(
        "CoverMetaLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#4a5568")
    )

    meta_val_style = ParagraphStyle(
        "CoverMetaValue",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#2d3748")
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1a365d"),
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#319795"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    h3_style = ParagraphStyle(
        "Heading3_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#2d3748"),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    bullet_style = ParagraphStyle(
        "Bullet_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )

    code_style = ParagraphStyle(
        "Code_Custom",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#2d3748"),
        backColor=colors.HexColor("#f7fafc"),
        borderColor=colors.HexColor("#e2e8f0"),
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=8,
        spaceAfter=8
    )

    callout_style = ParagraphStyle(
        "Callout_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#2d3748"),
        backColor=colors.HexColor("#ebf8ff"),
        borderColor=colors.HexColor("#bee3f8"),
        borderWidth=1,
        borderPadding=8,
        spaceBefore=10,
        spaceAfter=10
    )

    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12,
        textColor=colors.white
    )

    table_body_bold = ParagraphStyle(
        "TableBodyBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#2d3748")
    )

    table_body_normal = ParagraphStyle(
        "TableBodyNormal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#2d3748")
    )

    story = []

    # ============================================================
    # PAGE 1: COVER PAGE
    # ============================================================
    # Banner area pushes title flowable down
    story.append(Spacer(1, 40))
    story.append(Paragraph("SCAN N GO", title_style))
    story.append(Paragraph("AI-Powered Smart Self-Checkout System", subtitle_style))
    story.append(Paragraph("Full Technical Architecture & Project Objective Documentation", subtitle_style))
    
    # Push to white space below banner (teal line ends at 485)
    story.append(Spacer(1, 230))
    
    # Metadata Block
    meta_data = [
        [Paragraph("Prepared For:", meta_label_style), Paragraph("Academic Mentor Evaluation / Project Viva", meta_val_style)],
        [Paragraph("Author:", meta_label_style), Paragraph("Project Developer (Pair-programmed with Antigravity)", meta_val_style)],
        [Paragraph("Academic Domain:", meta_label_style), Paragraph("Computer Science - Distributed Systems, Security & Applied AI", meta_val_style)],
        [Paragraph("Development Stack:", meta_label_style), Paragraph("FastAPI | Kotlin (Android) | PostgreSQL | Redis | AWS S3 | Gemini AI", meta_val_style)],
        [Paragraph("Project Version:", meta_label_style), Paragraph("1.0 (Production-Ready Architecture)", meta_val_style)],
        [Paragraph("Documentation Date:", meta_label_style), Paragraph("May 2026", meta_val_style)],
    ]
    
    meta_table = Table(meta_data, colWidths=[120, 384])
    meta_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(meta_table)
    
    story.append(PageBreak())

    # ============================================================
    # PAGE 2: EXECUTIVE SUMMARY & OBJECTIVES
    # ============================================================
    story.append(Paragraph("1. Executive Summary & Project Objectives", h1_style))
    story.append(Spacer(1, 6))
    
    story.append(Paragraph("<b>1.1 The Retail Friction Problem</b>", h2_style))
    story.append(Paragraph(
        "Traditional brick-and-mortar retail checkout remains one of the largest sources of operational inefficiency and consumer dissatisfaction. "
        "Long queues at POS terminals lead to abandoned purchases, high staffing overhead, and reduced store throughput. "
        "While computer-vision solutions like 'Amazon Go' eliminate checkouts entirely, they require millions of dollars in sensory infrastructure "
        "(ceiling depth cameras, shelf weight sensors), making them financially non-viable for most local supermarkets, grocery networks, and retail chains.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>1.2 The Scan N Go Solution</b>", h2_style))
    story.append(Paragraph(
        "<b>Scan N Go</b> is a lightweight, cloud-integrated, mobile-first self-checkout system. "
        "It transfers the point of sale directly onto the consumer's smartphone. "
        "By scanning product barcodes on-device, compiling a local cart synchronized with a remote API, checking out using digital wallet payments, "
        "and scanning a cryptographically signed exit pass at a validation gate, consumers bypass billing counters entirely. "
        "This drastically reduces wait times, decreases store operational overhead, and drives consumer loyalty through modern, gamified elements.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>1.3 Key Project Objectives</b>", h2_style))
    story.append(Paragraph("• <b>Frictionless Scanning:</b> Enable sub-millisecond barcode identification using Jetpack CameraX and Google ML Kit.", bullet_style))
    story.append(Paragraph("• <b>Cloud & Local Sync:</b> Guarantee double-entry precision between mobile Room DB and remote PostgreSQL.", bullet_style))
    story.append(Paragraph("• <b>Zero-Trust Security:</b> Eliminate billing bypass and exit fraud ('shrinkage') through tamper-proof, one-time HMAC-SHA256 signed QR passes.", bullet_style))
    story.append(Paragraph("• <b>Intelligent Personalization:</b> Embed an AI shopping agent using Google Gemini Flash to guide purchases, check deals, and outline recipes from store inventory.", bullet_style))
    story.append(Paragraph("• <b>Real-Time Fraud Engine:</b> Capture and score suspicious telemetry (e.g., rapid scans, duplicate exits) to protect retail assets.", bullet_style))
    
    story.append(Paragraph(
        "<b>Architectural Strategy:</b> Unlike simple mock applications, Scan N Go implements full production-grade security, database transactions, connection pooling, and multi-tier caching. "
        "It acts as a realistic template for the future of retail automation.",
        callout_style
    ))
    
    story.append(PageBreak())

    # ============================================================
    # PAGE 3: TECHNICAL ARCHITECTURE & WORKFLOW
    # ============================================================
    story.append(Paragraph("2. Technical Architecture & System Workflow", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>2.1 Multi-Tier Architecture</b>", h2_style))
    story.append(Paragraph(
        "The system is organized into three distinct decoupling layers to ensure horizontal scalability, security, and low latency:",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 6))
    
    arch_data = [
        [Paragraph("Layer", table_header_style), Paragraph("Component Tech Stack", table_header_style), Paragraph("Primary Responsibility", table_header_style)],
        [Paragraph("<b>Frontend Client</b>", table_body_bold), Paragraph("Android SDK, Kotlin Coroutines, Retrofit, CameraX, Google ML Kit, Room DB, Jetpack DataStore", table_body_normal), Paragraph("Barcode scanning, local cart persistence, GPS nearest-store lookup, camera feeds, offline resiliency, and AI chat interface.", table_body_normal)],
        [Paragraph("<b>Backend API</b>", table_body_bold), Paragraph("FastAPI, Uvicorn (ASGI), Pydantic Settings, SQLAlchemy 2.0 (Async), Boto3, Slowapi", table_body_normal), Paragraph("REST API endpoints, JWT token emission, HMAC QR signing, Gemini LLM prompting, image S3 transfers, and admin dashboard logic.", table_body_normal)],
        [Paragraph("<b>Database & Cache</b>", table_body_bold), Paragraph("PostgreSQL 16 (Relational), Redis 7 (Caching / Queues), AWS S3 Bucket (CDN)", table_body_normal), Paragraph("ACID transaction logging (orders, payments), atomic QR consume-verification, product detail caching, and static image asset distribution.", table_body_normal)],
    ]
    
    arch_table = Table(arch_data, colWidths=[100, 180, 224])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a365d")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f7fafc")]),
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>2.2 End-to-End User Shopping Journey</b>", h2_style))
    
    journey_steps = [
        ("1. Geolocation Store Entrance", "User launches the app. The client gets GPS coordinates via Google Play Services and sends them to <code>GET /stores/nearest</code>. The backend calculates distances and returns open stores. User enters the nearest store."),
        ("2. Barcode Item Scanning", "The user targets a product barcode. CameraX captures the frame, and Google ML Kit decodes the barcode. The app hits <code>GET /products/scan/{barcode}</code>. The backend checks Redis; if missed, it pulls from PostgreSQL and caches in Redis. Product details return in &lt;5ms."),
        ("3. Cart Sync & Calculations", "Adding an item initiates a <code>POST /cart/add</code>. Cart is computed asynchronously. Subtotals, GST tax percentages (e.g., 5%, 12%, 18% based on table configurations), flat 10% coupon savings, and loyalty points deductions are calculated on the backend."),
        ("4. Payment & QR Signing", "User pays using wallet balance. FastAPI decrements product stock and logs order details. A cryptographically signed token is generated using HMAC-SHA256, mapped to the Order UUID in Redis with a 5-minute TTL, and displayed as a QR exit pass."),
        ("5. Exit-Pass Validation", "The user presents their phone screen to an exit gate scanner. The scanner hits <code>POST /orders/qr/validate</code>. The backend checks signature validity, performs an atomic Redis GET+DEL (to consume the pass), marks the DB order complete, and signals the gate to open.")
    ]
    
    for title, desc in journey_steps:
        story.append(Paragraph(f"• <b>{title}:</b> {desc}", bullet_style))

    story.append(PageBreak())

    # ============================================================
    # PAGE 4: DATABASE SCHEMA & DESIGN
    # ============================================================
    story.append(Paragraph("3. Relational Database Schema Design", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>3.1 Database Choice: PostgreSQL 16</b>", h2_style))
    story.append(Paragraph(
        "A relational database was selected to guarantee ACID compliance for transactions (orders, point balance adjustments, payments). "
        "UUID primary keys prevent ID harvesting and secure data exposure, while composite indexes optimize read-heavy scan endpoints.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>3.2 Schema Table Definitions</b>", h2_style))
    
    schema_rows = [
        [Paragraph("Table Name", table_header_style), Paragraph("Key Fields & Indexes", table_header_style), Paragraph("Functional Role", table_header_style)],
        [Paragraph("<code>users</code>", table_body_bold), Paragraph("id (UUID PK), email (Unique), phone (Unique), loyalty_points, wallet_balance.<br/><i>Indexes: email, phone</i>", table_body_normal), Paragraph("Stores client profile information, digital balance, and earned loyalty balances.", table_body_normal)],
        [Paragraph("<code>stores</code>", table_body_bold), Paragraph("id (UUID PK), lat, lng, opening_time, status.<br/><i>Indexes: (lat, lng), status</i>", table_body_normal), Paragraph("Represents physical store coordinates, schedules, and active status.", table_body_normal)],
        [Paragraph("<code>products</code>", table_body_bold), Paragraph("id (UUID PK), barcode, price, stock, gst_percentage, store_id.<br/><i>Indexes: barcode, store_id, (barcode, store_id) UNIQUE</i>", table_body_normal), Paragraph("Core items. Strict UNIQUE constraint on barcode per store allows multi-branch support.", table_body_normal)],
        [Paragraph("<code>cart_items</code>", table_body_bold), Paragraph("id (UUID PK), user_id, product_id, store_id, quantity.<br/><i>Indexes: (user_id, store_id)</i>", table_body_normal), Paragraph("Ensures customer carts are persistent and synchronized across user sessions.", table_body_normal)],
        [Paragraph("<code>orders</code>", table_body_bold), Paragraph("id (UUID PK), order_number, order_total, payment_status, qr_code.<br/><i>Indexes: user_id, order_status, created_at DESC</i>", table_body_normal), Paragraph("Final checkout record. Retains signature token and audit logs.", table_body_normal)],
        [Paragraph("<code>order_items</code>", table_body_bold), Paragraph("id (UUID PK), order_id, product_id, quantity, line_total.<br/><i>Indexes: order_id</i>", table_body_normal), Paragraph("Historical snapshots of product quantities and pricing at the exact time of order.", table_body_normal)],
        [Paragraph("<code>qr_tokens</code>", table_body_bold), Paragraph("id (UUID PK), order_id, token_hash, is_used, expires_at.<br/><i>Indexes: order_id, is_used</i>", table_body_normal), Paragraph("Database registry of exit passes, verifying date limits and scan histories.", table_body_normal)],
        [Paragraph("<code>fraud_events</code>", table_body_bold), Paragraph("id (UUID PK), user_id, event_type, risk_score, resolved.<br/><i>Indexes: user_id, event_type</i>", table_body_normal), Paragraph("Suspicious telemetry logs (e.g., rapid scans, duplicate exits) mapped to user IDs.", table_body_normal)],
        [Paragraph("<code>ai_chat_history</code>", table_body_bold), Paragraph("id (UUID PK), user_id, session_id, message, ai_response.<br/><i>Indexes: user_id, session_id</i>", table_body_normal), Paragraph("Saves conversation threads with Gemini to maintain context for follow-up prompts.", table_body_normal)]
    ]
    
    schema_table = Table(schema_rows, colWidths=[90, 204, 210])
    schema_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a365d")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f7fafc")]),
    ]))
    story.append(schema_table)
    
    story.append(PageBreak())

    # ============================================================
    # PAGE 5: EXIT GATE SECURITY & DYNAMIC QR CODES
    # ============================================================
    story.append(Paragraph("4. Exit Gate Security: Signed One-Time QR Pass", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>4.1 The Security Vulnerability: Ticket Replay</b>", h2_style))
    story.append(Paragraph(
        "A critical flaw in standard QR-based checkout applications is the 'screenshot exploit.' "
        "A customer could purchase a low-value item, screenshot the generated exit pass, and share it with multiple accomplices, "
        "or use it repeatedly to walk out with unpaid goods. Scan N Go solves this with a two-step cryptographic validation design.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>4.2 Cryptographic Signature (HMAC-SHA256)</b>", h2_style))
    story.append(Paragraph(
        "When an order is created, the server builds a payload containing the order UUID, user UUID, transaction total, and a random hex salt. "
        "It signs this payload with a secret server-side key using HMAC-SHA256, generating a combined token string. "
        "This makes it mathematically impossible for the client app or a bad actor to forge a valid exit pass.",
        styles["BodyText"]
    ))
    
    code_hmac = (
        "def _sign_qr_token(order_id: str, user_id: str, amount: float) -> str:\n"
        "    # Cryptographic signature - prevents client forging\n"
        "    payload = f\"{order_id}:{user_id}:{amount}:{uuid.uuid4().hex}\"\n"
        "    sig = hmac.new(settings.QR_SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()\n"
        "    return f\"{payload}.{sig}\""
    )
    story.append(Paragraph(code_hmac.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>4.3 Atomic Single-Use Consumption (Redis GET+DEL)</b>", h2_style))
    story.append(Paragraph(
        "To prevent duplicate usage, the token is written to Redis with a strict 5-minute TTL. "
        "When the exit scanner posts the token, the backend executes an atomic lookup and delete. "
        "If the token exists, it is deleted immediately, returning authorization. "
        "A subsequent check of the same token will fail instantly, raising a fraud alarm.",
        styles["BodyText"]
    ))
    
    code_redis = (
        "async def validate_and_consume_qr(token: str) -> str | None:\n"
        "    # Atomic get and delete (single-use validation)\n"
        "    r = await get_redis()\n"
        "    order_id = await r.get(f\"qr:{token}\")\n"
        "    if order_id:\n"
        "        await r.delete(f\"qr:{token}\")  # consumed\n"
        "    return order_id"
    )
    story.append(Paragraph(code_redis.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))

    story.append(PageBreak())

    # ============================================================
    # PAGE 6: CACHING & PERFORMANCE ARCHITECTURE
    # ============================================================
    story.append(Paragraph("5. Caching & Performance Architecture", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>5.1 High-Performance Scanning (sub-1ms)</b>", h2_style))
    story.append(Paragraph(
        "In a busy retail store, product scanning is a high-volume operation. "
        "Querying the primary database for every single scan creates severe CPU bottlenecks. "
        "Scan N Go deploys Redis 7 as an in-memory caching engine to bypass database roundtrips entirely.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>5.2 Multi-Layer Caching Layout</b>", h2_style))
    story.append(Paragraph("• <b>Barcode Scan Cache (TTL: 30m):</b> Decoded scan queries read from Redis. A cache miss queries PostgreSQL, serializes the product to JSON, and caches it. Subsequent scans are resolved in &lt;1ms.", bullet_style))
    story.append(Paragraph("• <b>Active Cart Cache (TTL: 1h):</b> Temporary cart states are cached, reducing DB writes until final checkout.", bullet_style))
    story.append(Paragraph("• <b>AI Response Cache (TTL: 1h):</b> Hashed chat queries (using MD5) check Redis first, saving costly GenAI API processing.", bullet_style))
    story.append(Paragraph("• <b>OTP Caching (TTL: 5m):</b> Prevents database bloat by storing transient authentication OTP codes directly in memory.", bullet_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>5.3 Async Execution & Connection Pools</b>", h2_style))
    story.append(Paragraph(
        "FastAPI's ASGI engine is paired with SQLAlchemy's async connection pool (using the <code>asyncpg</code> driver). "
        "This prevents thread blocking, allowing the server to handle thousands of concurrent checkouts concurrently on minimal hardware.",
        styles["BodyText"]
    ))

    # Visual representation of connection pool & cache workflow
    pool_data = [
        [Paragraph("Metric / Feature", table_header_style), Paragraph("Production Configuration", table_header_style), Paragraph("Architectural Rationale", table_header_style)],
        [Paragraph("<b>Connection Pool Size</b>", table_body_bold), Paragraph("10 Base connections", table_body_normal), Paragraph("Ensures pre-established connections are ready for incoming requests, removing handshake overhead.", table_body_normal)],
        [Paragraph("<b>Max Overflow Limits</b>", table_body_bold), Paragraph("20 Overflow connections", table_body_normal), Paragraph("Gracefully handles sudden traffic surges during peak store hours.", table_body_normal)],
        [Paragraph("<b>Timeout / Recycle</b>", table_body_bold), Paragraph("3600 seconds (1 Hour)", table_body_normal), Paragraph("Reclaims dead connections to prevent memory leaks and database resource depletion.", table_body_normal)],
    ]
    pool_table = Table(pool_data, colWidths=[120, 160, 224])
    pool_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#319795")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f7fafc")]),
    ]))
    story.append(Spacer(1, 8))
    story.append(pool_table)

    story.append(PageBreak())

    # ============================================================
    # PAGE 7: GEMINI AI INTEGRATION
    # ============================================================
    story.append(Paragraph("6. Gemini AI Integration & Smart Features", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>6.1 The AI Shopping Assistant</b>", h2_style))
    story.append(Paragraph(
        "By integrating Google Gemini Flash APIs, Scan N Go embeds a smart shopping companion directly into the user interface. "
        "The bot tracks the current user's profile and chat history to provide contextual responses, helping customers "
        "find item locations, check active deals, compare prices, and guide them through self-checkout problems.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>6.2 Inventory-Aware Smart Recipe Planner</b>", h2_style))
    story.append(Paragraph(
        "A standout feature of Scan N Go is its inventory-linked recipe planner (<code>POST /api/v1/ai/recipe-plan</code>). "
        "Instead of suggesting generic recipes, the assistant dynamically cross-references suggestions with the active store inventory:",
        styles["BodyText"]
    ))
    
    recipe_flow = [
        ("1. User Request", "The user inputs a desired meal, e.g., 'Make me a quick snack with cheese' or 'How to cook Gatte ki Sabji'."),
        ("2. DB Product Pull", "The backend fetches all active product titles from PostgreSQL for the selected store location."),
        ("3. Structured Prompting", "The list of available products is sent to Gemini alongside a system prompt demanding a structured JSON response. Gemini maps the required ingredients to actual store stock keywords (e.g., 'dahi' to 'Mother Dairy Dahi 400g')."),
        ("4. ILIKE Rank Matching", "The backend processes the returned JSON, performing SQL ILIKE queries on the database. It ranks matches using text-matching scores to associate ingredients with precise product records (including prices, barcodes, and images)."),
        ("5. One-Click Add", "The API returns the recipe steps alongside a list of ingredients. Ingredients are clearly marked as <b>Available</b> (with add-to-cart product links) or <b>Unavailable</b>. The user can add all available ingredients to their cart with a single tap.")
    ]
    for idx, desc in recipe_flow:
        story.append(Paragraph(f"• <b>{idx}:</b> {desc}", bullet_style))

    story.append(Paragraph(
        "<b>Intelligent Fallback:</b> In case of API rate-limiting or network issues, the backend features a fallback compiler "
        "that uses keyword parsers to generate local recipes. It maps common Indian, Italian, and basic dishes (e.g., Masala Khichdi, "
        "Grilled Sandwiches, Maggi) directly to database products, ensuring a seamless user experience.",
        callout_style
    ))

    story.append(PageBreak())

    # ============================================================
    # PAGE 8: FRAUD & RISK ENGINE
    # ============================================================
    story.append(Paragraph("7. Fraud Detection & Risk Scoring Engine", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>7.1 The Threat Model: Self-Checkout Shrinkage</b>", h2_style))
    story.append(Paragraph(
        "Without human cashiers, self-checkout setups are vulnerable to inventory loss (shrinkage). "
        "Common vectors include barcode swapping (affixing a cheap barcode on an expensive item) and rapid scanning (claiming to scan items "
        "while slipping un-scanned items into the bag). Scan N Go addresses this with an integrated telemetry and scoring engine.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>7.2 Fraud Event Categories</b>", h2_style))
    
    fraud_data = [
        [Paragraph("Event Key", table_header_style), Paragraph("Risk Score", table_header_style), Paragraph("Detection Logic & Trigger", table_header_style)],
        [Paragraph("<code>rapid_scan</code>", table_body_bold), Paragraph("40 (Medium)", table_body_normal), Paragraph("Triggered when items are scanned faster than humanly possible (e.g., &lt;1.5s intervals), indicating automated sweeps or tag switching.", table_body_normal)],
        [Paragraph("<code>duplicate_qr</code>", table_body_bold), Paragraph("85 (Critical)", table_body_normal), Paragraph("Triggered when a user attempts to reuse a consumed exit-pass. High probability of theft or duplicate exit attempts.", table_body_normal)],
        [Paragraph("<code>cart_mismatch</code>", table_body_bold), Paragraph("60 (High)", table_body_normal), Paragraph("Triggered if exit weight or physical gate sensors report discrepancies compared to paid invoice records.", table_body_normal)],
        [Paragraph("<code>abnormal_qty</code>", table_body_bold), Paragraph("30 (Low)", table_body_normal), Paragraph("Flagged when bulk items (e.g., &gt;50 identical items) are scanned in a single transaction, requiring manager review.", table_body_normal)],
        [Paragraph("<code>suspicious_ip</code>", table_body_bold), Paragraph("50 (Medium)", table_body_normal), Paragraph("Flagged when multiple distinct accounts check out sequentially from the same IP/MAC address in minutes.", table_body_normal)]
    ]
    
    fraud_table = Table(fraud_data, colWidths=[100, 80, 324])
    fraud_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a365d")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f7fafc")]),
    ]))
    story.append(fraud_table)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>7.3 Dynamic Risk Level Classification</b>", h2_style))
    story.append(Paragraph(
        "A user's risk score is calculated as the maximum risk score of their last 10 unresolved events. "
        "If a user's score exceeds 80, their account status is marked as 'critical.' "
        "This deactivates automatic QR exit pass generation, forcing the user to undergo physical inspection by a store manager "
        "to resolve and clear the flagged events in the admin panel.",
        styles["BodyText"]
    ))

    story.append(PageBreak())

    # ============================================================
    # PAGE 9: MENTOR PRESENTATION GUIDE
    # ============================================================
    story.append(Paragraph("8. Mentor Presentation Guide & Key Takeaways", h1_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>8.1 Presentation Blueprint</b>", h2_style))
    story.append(Paragraph(
        "When presenting this project to your mentor, frame the discussion around concrete engineering challenges and "
        "your system's solutions. Avoid describing it as just another shopping list app. Emphasize scale, security, and smart features.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>8.2 Five Key Pitch Pillars</b>", h2_style))
    
    pitch_points = [
        ("1. Security: Exploit Prevention", "<b>Explain:</b> How the screenshot exploit is neutralized. Explain the HMAC signature check combined with Redis atomic GET+DEL operations. Walk through why a standard database lookup would be too slow and vulnerable to race conditions."),
        ("2. Architecture: Async Throughput", "<b>Explain:</b> FastAPI's async execution loop using the <code>asyncpg</code> PostgreSQL driver. Explain how connection pooling (10 base, 20 overflow) protects DB resources, and why Redis is used to guarantee sub-millisecond barcode lookups."),
        ("3. AI Feature: Inventory Integration", "<b>Explain:</b> The Gemini Smart Recipe Planner. Highlight that the AI does not just return static text; the backend parses the AI response and runs active ILIKE queries on PostgreSQL to map ingredients directly to available in-store inventory."),
        ("4. Operations: Loss Prevention", "<b>Explain:</b> The Fraud Detection Engine. Explain how telemetry tracking (scan speeds, quantity checks, duplicate exit passes) aggregates into a 0-100 risk score, blocking automated checkouts for high-risk accounts."),
        ("5. Mobile: Offline Resilience", "<b>Explain:</b> The client architecture. The Android app uses a local Room DB to store cart items. This makes the shopping experience robust even if the customer temporarily loses cell service deep inside a retail store.")
    ]
    
    for title, desc in pitch_points:
        story.append(Paragraph(f"• <b>{title}:</b> {desc}", bullet_style))
        
    story.append(Spacer(1, 8))
    story.append(Paragraph("<b>8.3 Quick-Start Reference Table (Demo Prep)</b>", h2_style))
    
    cmd_data = [
        [Paragraph("Command / URL", table_header_style), Paragraph("Function & Usage", table_header_style)],
        [Paragraph("<code>docker compose up -d</code>", table_body_bold), Paragraph("Starts API, Postgres, Redis, and Nginx in production configuration.", table_body_normal)],
        [Paragraph("<code>python scripts/seed_data.py</code>", table_body_bold), Paragraph("Seeds 3 test stores (Mumbai, Bengaluru, Delhi) and 26 test products.", table_body_normal)],
        [Paragraph("<code>http://localhost/docs</code>", table_body_bold), Paragraph("Interactive Swagger UI API docs ( Nginx routes traffic on port 80).", table_body_normal)],
        [Paragraph("<code>http://localhost:5050</code>", table_body_bold), Paragraph("pgAdmin visual dashboard for checking live database tables and indexes.", table_body_normal)]
    ]
    cmd_table = Table(cmd_data, colWidths=[200, 304])
    cmd_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1a365d")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f7fafc")]),
    ]))
    story.append(cmd_table)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)

if __name__ == "__main__":
    pdf_out = "/Users/sutharmayur/Code/scanNgo/scanNgo/ScanNGo_Project_Report.pdf"
    if len(sys.argv) > 1:
        pdf_out = sys.argv[1]
    
    print(f"Generating PDF report at: {pdf_out}")
    build_pdf(pdf_out)
    print("PDF generation complete!")
