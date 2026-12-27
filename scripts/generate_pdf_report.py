"""Generate a clean, executive PDF report for NightPulse: topic headline first, Vishesh Tomar only, 1-page CFO Memo on Page 1, followed by Pages 2-4."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT_PDF = Path("reports/NightPulse_CFO_Report_Vishesh_Tomar.pdf")

# Clean editorial print palette anchored to NightPulse identity
INK = colors.HexColor("#171324")
MUTED = colors.HexColor("#52496A")
PURPLE = colors.HexColor("#4C1D95")
VIOLET = colors.HexColor("#6D28D9")
BG_TINT = colors.HexColor("#F5F3FF")
BG_SOFT = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#DDD6FE")


def _footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(15 * mm, 10 * mm, "NightPulse — Late-Night Profitability & Experimentation Report  |  Vishesh Tomar")
    canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _build_table(
    data: list[list],
    col_widths: list[float],
    header_bg=PURPLE,
    right_cols: set[int] | None = None,
    font_size: float = 7.4,
) -> Table:
    right_cols = right_cols or set()
    base = getSampleStyleSheet()["Normal"]
    hdr_left = ParagraphStyle(
        "HdrL",
        parent=base,
        fontName="Helvetica-Bold",
        fontSize=font_size + 0.2,
        leading=font_size + 2.1,
        textColor=colors.white,
        alignment=TA_LEFT,
    )
    hdr_right = ParagraphStyle("HdrR", parent=hdr_left, alignment=TA_RIGHT)
    cell_left = ParagraphStyle(
        "CellL",
        parent=base,
        fontName="Helvetica",
        fontSize=font_size,
        leading=font_size + 2.0,
        textColor=INK,
        alignment=TA_LEFT,
    )
    cell_right = ParagraphStyle("CellR", parent=cell_left, alignment=TA_RIGHT)

    wrapped_rows: list[list] = []
    for r_idx, row in enumerate(data):
        wrapped_row = []
        for c_idx, val in enumerate(row):
            if isinstance(val, Paragraph):
                wrapped_row.append(val)
            else:
                st = (
                    (hdr_right if c_idx in right_cols else hdr_left)
                    if r_idx == 0
                    else (cell_right if c_idx in right_cols else cell_left)
                )
                wrapped_row.append(Paragraph(str(val), st))
        wrapped_rows.append(wrapped_row)

    tbl = Table(wrapped_rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), header_bg),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 4.2),
                ("TOPPADDING", (0, 0), (-1, 0), 4.2),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG_SOFT]),
                ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
                ("TOPPADDING", (0, 1), (-1, -1), 3.0),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 3.0),
            ]
        )
    )
    return tbl


def build_pdf() -> Path:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=12 * mm,
        bottomMargin=14 * mm,
        title="NightPulse: Late-Night Grocery Delivery Profitability, Experimentation & Strategy Report",
        author="Vishesh Tomar",
    )

    styles = getSampleStyleSheet()
    kicker = ParagraphStyle("Kicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.8, textColor=VIOLET, spaceAfter=2)
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=15.0, leading=18.2, textColor=INK, spaceAfter=3)
    subtitle_style = ParagraphStyle("Sub", parent=styles["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.5, textColor=MUTED, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.0, leading=13.5, textColor=PURPLE, spaceBefore=6, spaceAfter=3.5)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=8.6, leading=12.1, textColor=INK, spaceAfter=4.5)
    small = ParagraphStyle("Small", parent=styles["Normal"], fontName="Helvetica", fontSize=7.8, leading=10.6, textColor=MUTED, spaceAfter=4)
    cell = ParagraphStyle("Cell", parent=styles["Normal"], fontName="Helvetica", fontSize=7.4, leading=9.8, textColor=INK)
    cell_bold = ParagraphStyle("CellBold", parent=cell, fontName="Helvetica-Bold")
    memo_box_style = ParagraphStyle("MemoBox", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.8, textColor=INK)

    story = []

    # =========================================================================
    # PAGE 1 — TOPIC HEADLINE + AUTHOR ONLY + 1-PAGE CFO MEMORANDUM
    # =========================================================================
    story.append(Paragraph("ZIPPTO NIGHT OWL (00:00–04:00 IST)  •  PROFITABILITY &amp; EXPERIMENTATION INVESTIGATION", kicker))
    story.append(Paragraph("NightPulse: Late-Night Grocery Delivery Profitability, Experimentation &amp; Strategy Report", h1))
    story.append(Paragraph("<b>Prepared by:</b> Vishesh Tomar   |   <b>Date:</b> 27 December 2026", subtitle_style))

    story.append(Paragraph("Executive CFO Memorandum", h2))
    meta_tbl = Table(
        [
            [
                Paragraph("<b>TO:</b> Chief Financial Officer &amp; Executive Leadership, Zippto", cell),
                Paragraph("<b>DATE:</b> 27 December 2026", cell),
            ],
            [
                Paragraph("<b>FROM:</b> Vishesh Tomar", cell),
                Paragraph("<b>SCOPE:</b> 16 Weeks · 316,981 Delivered Orders · 42,000 Experiment Users", cell),
            ],
        ],
        colWidths=[88 * mm, 92 * mm],
    )
    meta_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BG_TINT),
                ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
                ("LINEBELOW", (0, 0), (-1, 0), 0.35, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(meta_tbl)
    story.append(Spacer(1, 5))

    verdict_tbl = Table(
        [
            [
                Paragraph(
                    "<b>Bottom Line Recommendation: Adopt selective continuation with immediate pricing and dark-store consolidation.</b> "
                    "Late-night delivery currently loses <b>-Rs.24.36 per order</b> (<b>-Rs.714,893</b> over 8 weeks; "
                    "<b>-Rs.34.44/order</b> under 1P unrecovered-refund sensitivity). Neither a nationwide shutdown nor keeping "
                    "blanket free delivery is optimal: variable fulfillment is already profitable (<b>+Rs.45.87/order</b>), "
                    "and reinstating the Rs.25 fee alongside Tier-2 hub consolidation flips 8-week night margin positive (<b>+Rs.76,754</b>; reaching <b>+Rs.591,954</b> under all-city 2-hub reform).",
                    memo_box_style,
                )
            ]
        ],
        colWidths=[180 * mm],
    )
    verdict_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BG_SOFT),
                ("LINEBEFORE", (0, 0), (0, -1), 3.0, VIOLET),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 5.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(verdict_tbl)
    story.append(Spacer(1, 4))

    story.append(Paragraph("What the Evidence Proves", h2))
    story.append(
        Paragraph(
            "<b>1. Fulfillment makes money; under-utilized night stores lose it.</b> Night baskets (Rs.475.08 AOV) are Rs.100.22 smaller than day "
            "baskets (Rs.575.30), and rider pay rises from Rs.34.81 to Rs.58.00/order. Even so, night orders earn <b>+Rs.45.87/order</b> in "
            "variable contribution before store rent. Losses occur because <b>Rs.2,060,800</b> in fixed store overhead (16 stores x 56 nights x Rs.2,300) "
            "adds <b>Rs.70.23/order</b> overall—and <b>Rs.101.80/order</b> in low-density Hyderabad.",
            body,
        )
    )
    story.append(
        Paragraph(
            "<b>2. Free delivery lifted trial orders, hurt unit margin, and faded to zero by Week 16.</b> Across all 42,000 randomized users "
            "(preserving zero-order customers), waiving the Rs.25 fee lifted 8-week night orders/user by <b>+14.85%</b> (0.7467 vs 0.6501, p = 1.66e-10) "
            "with no daytime cannibalization (+0.95%, p = 0.275). However, weekly lift fell from <b>+36.57% in Week 9 to -0.03% in Week 16 (p = 0.994)</b>, "
            "while variable contribution per assigned user dropped <b>-33.13% (-Rs.12.73/user)</b>.",
            body,
        )
    )
    story.append(
        Paragraph(
            "<b>3. Standard Rs.25 pricing flips Bengaluru profitable; Tier-2 cities require hub consolidation.</b> At Control's Rs.25 fee, variable CM "
            "rises to +Rs.59.13/order, lowering store break-even from 50.1 to <b>~38.9 orders/store-night</b>. Bengaluru (44.96/night) clears break-even "
            "immediately (+Rs.4.88/order projected), Mumbai (40.06/night) reaches near-parity (-Rs.3.71/order), while Gurugram and Hyderabad operate four "
            "half-empty dark stores each (~23 orders/night).",
            body,
        )
    )

    story.append(Paragraph("Four-City Action Matrix &amp; 30-Day Execution Plan", h2))
    memo_city_data = [
        ["City", "Orders / Night", "Actual CM/Ord (Primary / 1P)", "BE (@ Rs.25)", "Control-Rate Proj.", "Recommended Strategy"],
        ["Bengaluru", "44.96", "-Rs.4.69 / -Rs.15.06", "39.1", "+Rs.4.88/ord", "Retain 4 stores; restore Rs.25 fee"],
        ["Mumbai", "40.06", "-Rs.12.34 / -Rs.22.73", "39.0", "-Rs.3.71/ord", "Retain 4 stores; restore Rs.25 fee & trim promos"],
        ["Gurugram", "23.39", "-Rs.53.49 / -Rs.63.53", "39.6", "-Rs.50.94/ord", "Consolidate 4 night stores -> 2 central hubs"],
        ["Hyderabad", "22.59", "-Rs.54.67 / -Rs.63.64", "37.6", "-Rs.46.02/ord", "Consolidate 4 night stores -> 2 central hubs"],
    ]
    story.append(
        _build_table(
            memo_city_data,
            [21 * mm, 20 * mm, 37 * mm, 18 * mm, 26 * mm, 58 * mm],
            right_cols={1, 3},
            font_size=7.3,
        )
    )
    story.append(Spacer(1, 4))

    story.append(
        Paragraph(
            "<b>Immediate 3-Step Rollout:</b> (1) <b>Week 1:</b> End blanket free delivery and restore the Rs.25 night fee universally; limit NIGHT15 promos to Rs.600+ baskets. "
            "(2) <b>Weeks 2–3:</b> Consolidate Gurugram and Hyderabad night coverage from 4 stores to 2 central hubs per city, halving Tier-2 store burn (Rs.1.03M -> Rs.0.52M). "
            "(3) <b>Weeks 2–4:</b> Audit night-shift picking and cold-chain hygiene (night refunds run at 2.72% of GMV vs 1.81% day and occur equally on on-time deliveries). "
            "<b>Sensitivity Outcome (Not a Forecast):</b> Repricing + Tier-2 consolidation + refund parity flips 8-week night CM positive (<b>+Rs.76,754</b> at 672 store-nights under -10% volume); extending 2-hub consolidation across all 4 cities reaches <b>+Rs.591,954 (+Rs.22.42/order)</b>.",
            body,
        )
    )

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2 — DATA INTEGRITY AUDIT & ALL 12 BUSINESS QUESTIONS
    # =========================================================================
    story.append(Paragraph("SECTION 1  •  DATA INTEGRITY &amp; RECONCILIATION", kicker))
    story.append(Paragraph("Data Auditing &amp; Four Operational Anomalies Resolved", h2))
    story.append(
        Paragraph(
            "Raw transaction logs span 16 weeks (3 Aug – 22 Nov 2026 IST) across Zippto's app and legacy point-of-sale feeds. "
            "Running uncleaned aggregations without normalizing timezones, city labels, QA records, and delayed refund entries distorts key KPIs. "
            "Each cleaning rule below was validated prior to metric calculation, leaving 316,981 delivered orders with complete referential integrity.",
            body,
        )
    )
    clean_data = [
        ["Reconciliation Stage", "Removed", "Remaining", "Critical Operational Finding"],
        ["Raw transaction log ingestion", "—", "340,249", "238,025 mobile-app records (IST) + 102,224 legacy POS records (UTC 'Z')"],
        ["Normalize UTC->IST, city aliases & dedup order IDs", "-3,702", "336,547", "Caught 1,133 exact duplicates + 2,569 cross-system/spelling copies (0 attribute conflicts)"],
        ["Exclude synthetic QA test traffic", "-900", "335,647", "Removed 917 raw Rs.1.00 test orders (17 duplicated) carrying up to Rs.75 test promos"],
        ["Link & separate delayed refund entries", "-10,005", "325,642", "Fixed exact +6:00:00 refund delay that otherwise crosses 4,303 night/day & 33 launch lines"],
        ["Exclude cancelled attempts", "-8,661", "316,981", "Clean delivered orders across 16 weeks; 100% link integrity to stores, riders & users"],
    ]
    story.append(_build_table(clean_data, [52 * mm, 18 * mm, 20 * mm, 90 * mm], right_cols={1, 2}, font_size=7.2))
    story.append(Spacer(1, 8))

    story.append(Paragraph("SECTION 2  •  ALL 12 COMPETITION QUESTIONS", kicker))
    story.append(Paragraph("Complete Business Question Answer Table", h2))
    q12_data = [
        ["Q#", "Business Question", "Verified Final Answer", "Population, Denominator & Context"],
        [Paragraph("<b>Q1</b>", cell_bold), Paragraph("Cleaned delivered orders (16w)", cell), Paragraph("<b>316,981 delivered orders</b>", cell), Paragraph("All unique non-test DELIVERED orders (3 Aug–22 Nov 2026).", cell)],
        [Paragraph("<b>Q2</b>", cell_bold), Paragraph("Net GMV by city since launch, ranked", cell), Paragraph("<b>#1 Bengaluru: Rs.32,123,771.74</b><br/>#2 Mumbai: Rs.29,164,027.49<br/>#3 Gurugram: Rs.17,017,372.66<br/>#4 Hyderabad: Rs.16,815,852.52", cell), Paragraph("Orders >= 28 Sep 2026 IST (GMV minus linked refunds). Bengaluru & Mumbai drive 62.6% of Net GMV.", cell)],
        [Paragraph("<b>Q3</b>", cell_bold), Paragraph("Night order share since launch (%)", cell), Paragraph("<b>16.89%</b> (29,343 / 173,726)", cell), Paragraph("00:00–03:59 IST orders out of all 173,726 post-launch deliveries.", cell)],
        [Paragraph("<b>Q4</b>", cell_bold), Paragraph("Night & day AOV (GMV) since launch", cell), Paragraph("<b>Night: Rs.475.08 | Day: Rs.575.30</b>", cell), Paragraph("Night baskets are Rs.100.22 smaller (-17.4%), compressing per-order gross margin.", cell)],
        [Paragraph("<b>Q5</b>", cell_bold), Paragraph("Night & day on-time delivery %", cell), Paragraph("<b>Night: 80.31% | Day: 66.58%</b>", cell), Paragraph("Driven by relaxed night SLA (15m vs 10m day); actual mean latency is 12.51m vs 9.12m.", cell)],
        [Paragraph("<b>Q6</b>", cell_bold), Paragraph("Night & day CM per order since launch", cell), Paragraph("<b>Night: -Rs.24.36</b> (1P: -Rs.34.44)<br/><b>Day: +Rs.94.88</b> (1P: +Rs.86.76)", cell), Paragraph("Primary 22% Net-GMV basis; spans 896 store-nights (Rs.2,060,800 store rent).", cell)],
        [Paragraph("<b>Q7</b>", cell_bold), Paragraph("City with most negative night CM/order", cell), Paragraph("<b>Hyderabad</b> (-Rs.54.67 primary; -Rs.63.64 1P)", cell), Paragraph("22.59 orders/store-night pushes fixed store rent to Rs.101.80/order (Gurugram -Rs.53.49).", cell)],
        [Paragraph("<b>Q8</b>", cell_bold), Paragraph("Night repeat customer rate", cell), Paragraph("<b>85.72%</b> (7,687 / 8,968)", cell), Paragraph("Share of active night shoppers with 2+ night orders in 8 weeks (descriptive, not causal).", cell)],
        [Paragraph("<b>Q9</b>", cell_bold), Paragraph("Night & day refund rates (GMV %)", cell), Paragraph("<b>Night: 2.72% | Day: 1.81%</b>", cell), Paragraph("Linked to parent orders (4.62% vs 2.99% order incidence); night defect rate is 50% higher.", cell)],
        [Paragraph("<b>Q10</b>", cell_bold), Paragraph("Duplicate order rows removed", cell), Paragraph("<b>3,702 rows</b>", cell), Paragraph("1,133 exact + 2,569 cross-system/spelling duplicates across 340,249 raw rows.", cell)],
        [Paragraph("<b>Q11</b>", cell_bold), Paragraph("Raw rows stamped in UTC", cell), Paragraph("<b>102,224 rows</b> (30.04%)", cell), Paragraph("Exact match to legacy POS UTC 'Z' rows; normalizing prevents 3,438 false pre-launch night orders.", cell)],
        [Paragraph("<b>Q12</b>", cell_bold), Paragraph("Experiment night orders/user & % lift", cell), Paragraph("<b>Free: 0.7467 | Control: 0.6501</b><br/><b>Lift: +14.85%</b> (+0.0966/user)", cell), Paragraph("All 42,000 ITT users (21,098 vs 20,902), p = 1.66e-10; decayed to -0.03% by Week 16.", cell)],
    ]
    story.append(_build_table(q12_data, [11 * mm, 42 * mm, 49 * mm, 78 * mm], font_size=7.3))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3 — UNIT ECONOMICS, REFUND ACCOUNTING & EXPERIMENT ANALYSIS
    # =========================================================================
    story.append(Paragraph("SECTION 3  •  UNIT ECONOMICS &amp; ACCOUNTING SENSITIVITIES", kicker))
    story.append(Paragraph("Per-Order Financial Bridge &amp; Refund Accounting Parity", h2))
    story.append(
        Paragraph(
            "Zippto earns a 22% commission on net GMV (GMV minus promo discounts) plus delivery fees. Our primary model reduces this commission base by "
            "linked refunds—avoiding deducting refunds twice as both lost revenue and a 100% expense—while our 1P Sensitivity tests full unrecovered "
            "perishable write-offs (0.22 margin + 0.78 COGS). Both confirm identical economics: variable fulfillment makes money (+Rs.45.87), whereas fixed store overhead drives the loss.",
            body,
        )
    )

    pnl_data = [
        ["Per-Order Component (Rs., Post-Launch)", "Night (n = 29,343)", "Day (n = 144,383)", "Night - Day Gap"],
        ["Gross Merchandise Value (AOV)", "Rs.475.08", "Rs.575.30", "-Rs.100.22"],
        ["Gross Margin (22% of GMV)", "+Rs.104.52", "+Rs.126.57", "-Rs.22.05"],
        ["Promo Discount Margin Drag (22%)", "-Rs.2.39", "-Rs.2.58", "+Rs.0.19"],
        ["Refund Impact (22% of Refunded GMV)", "-Rs.2.84", "-Rs.2.29", "-Rs.0.55"],
        ["Delivery Fee Collected", "+Rs.11.58", "+Rs.15.00", "-Rs.3.42"],
        ["Net Revenue per Order (Primary)", "Rs.110.87", "Rs.136.70", "-Rs.25.83"],
        ["Rider Fulfillment Cost (Rs.58 Night vs Rs.34.81 Day)", "-Rs.58.00", "-Rs.34.81", "-Rs.23.19"],
        ["Packaging Cost", "-Rs.7.00", "-Rs.7.00", "Rs.0.00"],
        ["Variable Contribution Margin", "+Rs.45.87", "+Rs.94.88", "-Rs.49.02"],
        ["Night Store Fixed Cost (896 store-nights x Rs.2,300)", "-Rs.70.23", "Rs.0.00", "-Rs.70.23"],
        ["Net Contribution Margin (Primary Net-GMV Basis)", "-Rs.24.36", "+Rs.94.88", "-Rs.119.25"],
        ["Sensitivity 1: 1P Unrecovered Refund Loss (-100%)", "-Rs.34.44", "+Rs.86.76", "-Rs.121.20"],
        ["Sensitivity 2: Ex-Refund Delivered Benchmark (0%)", "-Rs.21.52", "+Rs.97.17", "-Rs.118.69"],
    ]
    story.append(_build_table(pnl_data, [82 * mm, 33 * mm, 33 * mm, 32 * mm], right_cols={1, 2, 3}, font_size=7.4))
    story.append(Spacer(1, 8))

    story.append(Paragraph("SECTION 4  •  RANDOMIZED FREE-DELIVERY EXPERIMENT (42,000 USERS)", kicker))
    story.append(Paragraph("Incremental Demand Proven — Margin &amp; Habit Case Refuted", h2))
    story.append(
        Paragraph(
            "Every customer was randomized 1:1 on 28 Sep 2026 at the customer level (21,098 free_delivery vs 20,902 control, 0 duplicates). Pre-launch "
            "covariates balanced cleanly across cities (chi-square p = 0.4925) and Weeks 1–8 order velocity (3.408 vs 3.414 orders/user, |SMD| = 0.003). "
            "Retaining the ~78.6% of assigned users with zero night orders ensures an unbiased Intention-to-Treat estimate:",
            body,
        )
    )
    exp_data = [
        ["Outcome (All 42,000 Assigned Users)", "Control", "Free Delivery", "Lift (%)", "Welch p-value", "Analytical Takeaway"],
        ["Night Orders / User (Primary ITT)", "0.6501", "0.7467", "+14.85%", "1.66e-10", "Genuine volume lift (95% CI +10.0% to +19.7%)"],
        ["Day Orders / User (Cannibalization)", "3.4213", "3.4539", "+0.95%", "0.275", "Zero daytime cannibalization"],
        ["Total Orders / User (Night + Day)", "4.0714", "4.2006", "+3.17%", "1.16e-04", "Net incremental orders across platform"],
        ["Night Variable CM / User (Primary)", "Rs.38.44", "Rs.25.71", "-33.13%", "7.31e-54", "Waiving Rs.25 fee destroyed -Rs.12.73/user"],
        ["Week 9 Launch vs Week 16 End", "0.0794 -> 0.0842", "0.1084 -> 0.0842", "+36.6% -> -0.03%", "5.6e-17 -> 0.994", "Novelty lift vanished completely by Week 16"],
    ]
    story.append(_build_table(exp_data, [44 * mm, 22 * mm, 23 * mm, 20 * mm, 21 * mm, 50 * mm], right_cols={1, 2, 3, 4}, font_size=7.2))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4 — FOUR-CITY MATRIX, CUSTOMERS, OPERATIONS & SCENARIOS
    # =========================================================================
    story.append(Paragraph("SECTION 5  •  CITIES, CUSTOMERS &amp; OPERATIONS", kicker))
    story.append(Paragraph("Geographic Divergence, Customer Overlap &amp; Fulfillment Reality", h2))
    city_full_data = [
        ["City", "Night Orders", "Night Net GMV", "Store Cost/Ord", "CM/Ord (Prim / 1P)", "RCT Lift (Holm p)", "Refund % / OTD %"],
        ["Bengaluru", "10,070", "Rs.4,672,821", "Rs.51.16", "-Rs.4.69 / -Rs.15.06", "+10.74% (0.011)", "2.78% / 80.26%"],
        ["Mumbai", "8,973", "Rs.4,124,152", "Rs.57.42", "-Rs.12.34 / -Rs.22.73", "+18.12% (8.2e-5)", "2.82% / 80.73%"],
        ["Gurugram", "5,239", "Rs.2,402,155", "Rs.98.34", "-Rs.53.49 / -Rs.63.53", "+21.88% (4.4e-4)", "2.73% / 79.92%"],
        ["Hyderabad", "5,061", "Rs.2,362,028", "Rs.101.80", "-Rs.54.67 / -Rs.63.64", "+10.47% (0.056)", "2.40% / 80.08%"],
    ]
    story.append(_build_table(city_full_data, [21 * mm, 20 * mm, 25 * mm, 23 * mm, 34 * mm, 28 * mm, 29 * mm], right_cols={1, 2, 3}, font_size=7.3))
    story.append(Spacer(1, 5))
    story.append(
        Paragraph(
            "<b>Customer Behaviour (Descriptive vs. Causal):</b> Out of 42,000 customers, 7,740 (18.43%) shopped both day and night, 1,228 (2.92%) "
            "were night-only, 28,612 (68.12%) were day-only, and 4,420 (10.52%) were inactive post-launch. While 85.72% of night shoppers placed 2+ "
            "night orders in 8 weeks, that cohort repeat metric is observational—not proof of durable retention given Week 16 RCT parity.",
            body,
        )
    )
    story.append(
        Paragraph(
            "<b>Operations Reality (SLA Illusion &amp; Refund Drivers):</b> Night on-time rate (80.31%) exceeds day (66.58%) purely because night SLA "
            "is 15 minutes instead of 10 minutes (actual mean delivery is 12.51 min vs 9.12 min; only 28.35% finish within 10 min). Furthermore, night "
            "orders delivered on time suffer a 4.68% refund incidence vs 4.40% for late deliveries—proving night refunds stem from picking or cold-chain "
            "quality rather than courier speed. Meanwhile, 71.8% of night orders arrive between 00:00 and 01:59 IST, whereas 03:00–03:59 brings just 10.1% "
            "of orders alongside the worst refund rate (3.26% GMV).",
            body,
        )
    )
    story.append(Spacer(1, 6))

    story.append(Paragraph("SECTION 6  •  NIGHTSHIFT SCENARIOS &amp; LIMITATIONS", kicker))
    story.append(Paragraph("Sensitivity Exploration (Not Predictive Forecasts)", h2))
    scen_data = [
        ["Scenario (All Cities, 8-Week Scale, Primary Basis)", "Orders", "Store-Nights", "Orders/Night", "Var CM/Ord", "Net CM/Ord", "Total Night CM"],
        ["Observed Baseline (Actual Blend)", "29,343", "896", "32.7", "+Rs.45.87", "-Rs.24.36", "-Rs.714,893"],
        ["Upside Reform (Rs.25 fee, 2 hubs/city, 1.81% refund, -50% NIGHT15, -10% vol)", "26,409", "448", "58.9", "+Rs.61.43", "+Rs.22.42", "+Rs.591,954"],
        ["Downside Stress (Rs.0 fee, Rs.64 rider, 3.5% refund, 4 stores/city)", "29,343", "896", "32.7", "+Rs.27.47", "-Rs.42.76", "-Rs.1,254,636"],
    ]
    story.append(_build_table(scen_data, [58 * mm, 16 * mm, 20 * mm, 20 * mm, 21 * mm, 21 * mm, 24 * mm], right_cols={1, 2, 3, 4, 5, 6}, font_size=7.2))
    story.append(Spacer(1, 5))
    story.append(
        Paragraph(
            "<b>Analytical Limits:</b> (1) Eight post-launch weeks cannot prove 6–12 month LTV or durable habit formation; (2) Rs.2,300/store-night is an "
            "aggregate fixed rate without labor/utility splits, so shortening midnight hours cannot be assumed to save pro-rata store cost without lease/shift review; "
            "(3) no SKU/category data exists to explain the Rs.100.22 smaller night basket; and (4) consolidating 4 -> 2 dark stores assumes overlapping catchment "
            "radii preserve the 15-minute SLA.",
            small,
        )
    )

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return OUT_PDF


if __name__ == "__main__":
    p = build_pdf()
    print("Generated PDF:", p.resolve(), "size:", p.stat().st_size, "bytes")
