"""
PDF report generation using ReportLab.

Converts report JSON content into formatted PDF documents
branded for the NITDA Social Media Trends Analytics Platform (NITDA-SMTAP).
Includes charts (pie, bar, line) rendered as vector graphics.
"""
import io
import logging
import os
from datetime import datetime
from xml.sax.saxutils import escape as _xml_escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
)
from reportlab.graphics.shapes import Drawing, String, Rect, Line
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart, HorizontalBarChart
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.charts.legends import Legend
from reportlab.graphics.widgets.markers import makeMarker

logger = logging.getLogger(__name__)

# -- Logo / branding ----------------------------------------------------------

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NITDA_LOGO_PATH = os.path.join(_BASE_DIR, "NITDA-logo.png")

PLATFORM_TITLE = "NITDA SOCIAL MEDIA TRENDS ANALYTICS PLATFORM (NITDA-SMTAP)"

PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 4 * cm  # usable width inside margins

# -- Colour palette (NITDA green) --------------------------------------------

NITDA_GREEN = colors.HexColor("#006633")
NITDA_GREEN_DARK = colors.HexColor("#004d26")
NITDA_GREEN_LIGHT = colors.HexColor("#e6f2ec")
NITDA_GREY = colors.HexColor("#6c757d")
NITDA_GREY_LINE = colors.HexColor("#dee2e6")

BRAND_DARK = NITDA_GREEN_DARK
BRAND_PRIMARY = NITDA_GREEN
HEADER_BG = NITDA_GREEN_DARK
ROW_ALT = NITDA_GREEN_LIGHT

POSITIVE_CLR = colors.HexColor("#27ae60")
NEUTRAL_CLR = colors.HexColor("#f39c12")
NEGATIVE_CLR = colors.HexColor("#e74c3c")

CHART_PALETTE = [
    colors.HexColor("#006633"),
    colors.HexColor("#2196F3"),
    colors.HexColor("#FF9800"),
    colors.HexColor("#e74c3c"),
    colors.HexColor("#9C27B0"),
    colors.HexColor("#00BCD4"),
    colors.HexColor("#795548"),
    colors.HexColor("#607D8B"),
    colors.HexColor("#E91E63"),
    colors.HexColor("#4CAF50"),
]

SENTIMENT_CLR_MAP = {
    "positive": POSITIVE_CLR,
    "neutral": NEUTRAL_CLR,
    "negative": NEGATIVE_CLR,
}


# =============================================================================
# Styles
# =============================================================================

def _build_styles():
    ss = getSampleStyleSheet()

    ss.add(ParagraphStyle("PlatformTitle", parent=ss["Title"],
        fontSize=11, leading=14, textColor=NITDA_GREEN,
        fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=2 * mm))
    ss.add(ParagraphStyle("ReportTitle", parent=ss["Title"],
        fontSize=20, leading=24, textColor=BRAND_DARK, spaceAfter=4 * mm))
    ss.add(ParagraphStyle("ReportSubtitle", parent=ss["Normal"],
        fontSize=10, textColor=NITDA_GREY, spaceAfter=6 * mm))
    ss.add(ParagraphStyle("Section", parent=ss["Heading2"],
        fontSize=14, textColor=NITDA_GREEN, spaceBefore=7 * mm,
        spaceAfter=3 * mm, borderWidth=0))
    ss.add(ParagraphStyle("Sub", parent=ss["Heading3"],
        fontSize=11, textColor=BRAND_DARK, spaceBefore=4 * mm,
        spaceAfter=2 * mm))
    ss.add(ParagraphStyle("Body", parent=ss["Normal"],
        fontSize=9, leading=13, textColor=colors.HexColor("#333333")))
    ss.add(ParagraphStyle("SmallGrey", parent=ss["Normal"],
        fontSize=8, textColor=NITDA_GREY))
    ss.add(ParagraphStyle("MetricValue", parent=ss["Normal"],
        fontSize=22, leading=26, textColor=BRAND_DARK,
        fontName="Helvetica-Bold", alignment=TA_CENTER))
    ss.add(ParagraphStyle("MetricLabel", parent=ss["Normal"],
        fontSize=8, textColor=NITDA_GREY, alignment=TA_CENTER))
    ss.add(ParagraphStyle("Cell", parent=ss["Normal"],
        fontSize=8, leading=11, textColor=colors.HexColor("#333333")))
    ss.add(ParagraphStyle("HdrCell", parent=ss["Normal"],
        fontSize=8, leading=11, textColor=colors.white,
        fontName="Helvetica-Bold"))
    return ss


# =============================================================================
# Low-level helpers
# =============================================================================

def _s(v, d="—"):
    return d if v is None else str(v)

def _esc(v):
    """Text for a Paragraph: ReportLab parses Paragraph text as markup, so data (post and article text, names,
    titles) is escaped and can never add tags such as <img src=...> (which would fetch a URL) or break the layout."""
    return _xml_escape("" if v is None else str(v))

def _n(n):
    if n is None: return "—"
    if isinstance(n, float): return f"{n:,.2f}"
    return f"{n:,}"

def _trunc(t, l=120):
    if not t: return ""
    t = t.replace("\n", " ").replace("\r", "")
    return (t[:l] + "...") if len(t) > l else t

def _divider():
    return HRFlowable(width="100%", thickness=0.5, color=NITDA_GREY_LINE,
                      spaceBefore=3 * mm, spaceAfter=3 * mm)

def _green_divider():
    return HRFlowable(width="60%", thickness=2, color=NITDA_GREEN,
                      spaceBefore=1 * mm, spaceAfter=6 * mm, hAlign="CENTER")


# =============================================================================
# Table builder
# =============================================================================

def _table(headers, rows, col_widths=None, sty=None):
    if not sty:
        sty = _build_styles()
    hdr = [Paragraph(_esc(h), sty["HdrCell"]) for h in headers]
    body = []
    for r in rows:
        body.append([Paragraph(_esc(c), sty["Cell"]) if not isinstance(c, Paragraph) else c for c in r])
    data = [hdr] + body
    if col_widths is None:
        col_widths = [CONTENT_W / len(headers)] * len(headers)
    t = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("TOPPADDING", (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.5, NITDA_GREY_LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(cmds))
    return t


# =============================================================================
# Metric cards
# =============================================================================

def _metric_cards(items, sty):
    """items = [(label, value), ...]"""
    if not items:
        return Spacer(1, 1)
    cells = []
    for label, val in items:
        display = _n(val) if isinstance(val, (int, float)) else _s(val)
        cells.append([
            Paragraph(_esc(display), sty["MetricValue"]),
            Paragraph(_esc(label), sty["MetricLabel"]),
        ])
    n = len(cells)
    cw = CONTENT_W / n
    t = Table([cells], colWidths=[cw] * n)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BOX", (0, 0), (-1, -1), 0.5, NITDA_GREY_LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, NITDA_GREY_LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8f9fa")),
    ]))
    return t


# =============================================================================
# CHART BUILDERS
# =============================================================================

def _pie_chart(data: dict, title: str = "", width: float = 220,
               height: float = 180, clr_map: dict | None = None) -> Drawing:
    """data = {label: value, ...}"""
    d = Drawing(width, height)
    items = [(k, v) for k, v in data.items() if v]
    if not items:
        d.add(String(width / 2, height / 2, "No data", textAnchor="middle",
                     fontSize=10, fillColor=NITDA_GREY))
        return d

    labels, values = zip(*items)
    pie = Pie()
    pie.x = 30
    pie.y = 20
    pie.width = min(width, height) - 50
    pie.height = pie.width
    pie.data = list(values)
    pie.labels = [f"{l} ({v})" for l, v in items]
    pie.sideLabels = True
    pie.slices.strokeWidth = 0.5
    pie.slices.strokeColor = colors.white
    pie.simpleLabels = 0
    pie.sideLabelsOffset = 0.1

    for i, label in enumerate(labels):
        clr = (clr_map or {}).get(label.lower(), CHART_PALETTE[i % len(CHART_PALETTE)])
        pie.slices[i].fillColor = clr
        pie.slices[i].popout = 2

    d.add(pie)
    if title:
        d.add(String(width / 2, height - 8, title, textAnchor="middle",
                     fontSize=9, fontName="Helvetica-Bold", fillColor=BRAND_DARK))
    return d


def _bar_chart(data: list[dict], cat_key: str, val_key: str,
               title: str = "", width: float = 460,
               height: float = 200, color=None) -> Drawing:
    """data = [{cat_key: ..., val_key: ...}, ...]"""
    d = Drawing(width, height)
    if not data:
        d.add(String(width / 2, height / 2, "No data", textAnchor="middle",
                     fontSize=10, fillColor=NITDA_GREY))
        return d

    cats = [str(item.get(cat_key, ""))[:16] for item in data]
    vals = [item.get(val_key, 0) or 0 for item in data]

    bc = VerticalBarChart()
    bc.x = 50
    bc.y = 30
    bc.width = width - 80
    bc.height = height - 60
    bc.data = [vals]
    bc.categoryAxis.categoryNames = cats
    bc.categoryAxis.labels.angle = 45 if len(cats) > 6 else 0
    bc.categoryAxis.labels.fontSize = 7
    bc.categoryAxis.labels.dy = -5
    bc.valueAxis.labels.fontSize = 7
    bc.valueAxis.valueMin = 0
    bc.bars[0].fillColor = color or NITDA_GREEN
    bc.bars[0].strokeColor = None
    bc.barWidth = max(4, min(20, (bc.width - 20) / max(len(cats), 1)))

    d.add(bc)
    if title:
        d.add(String(width / 2, height - 8, title, textAnchor="middle",
                     fontSize=9, fontName="Helvetica-Bold", fillColor=BRAND_DARK))
    return d


def _horizontal_bar(data: list[dict], cat_key: str, val_key: str,
                    title: str = "", width: float = 460,
                    height: float = None, color=None) -> Drawing:
    """Horizontal bar chart — good for ranked lists."""
    if not data:
        return Drawing(width, 40)
    n = len(data)
    if height is None:
        height = max(120, 28 * n + 50)

    d = Drawing(width, height)
    cats = [str(item.get(cat_key, ""))[:20] for item in reversed(data)]
    vals = [item.get(val_key, 0) or 0 for item in reversed(data)]

    bc = HorizontalBarChart()
    bc.x = 90
    bc.y = 25
    bc.width = width - 120
    bc.height = height - 50
    bc.data = [vals]
    bc.categoryAxis.categoryNames = cats
    bc.categoryAxis.labels.fontSize = 7
    bc.valueAxis.labels.fontSize = 7
    bc.valueAxis.valueMin = 0
    bc.bars[0].fillColor = color or NITDA_GREEN
    bc.bars[0].strokeColor = None

    d.add(bc)
    if title:
        d.add(String(width / 2, height - 8, title, textAnchor="middle",
                     fontSize=9, fontName="Helvetica-Bold", fillColor=BRAND_DARK))
    return d


def _line_chart(series: dict[str, list[tuple]], title: str = "",
                width: float = 460, height: float = 200,
                clr_map: dict | None = None) -> Drawing:
    """series = {name: [(x_idx, y_val), ...], ...}"""
    d = Drawing(width, height)
    if not series or all(len(v) == 0 for v in series.values()):
        d.add(String(width / 2, height / 2, "No data", textAnchor="middle",
                     fontSize=10, fillColor=NITDA_GREY))
        return d

    lp = LinePlot()
    lp.x = 50
    lp.y = 30
    lp.width = width - 80
    lp.height = height - 65

    names = list(series.keys())
    lp.data = [series[n] for n in names]

    for i, n in enumerate(names):
        clr = (clr_map or {}).get(n.lower(), CHART_PALETTE[i % len(CHART_PALETTE)])
        lp.lines[i].strokeColor = clr
        lp.lines[i].strokeWidth = 2
        lp.lines[i].symbol = makeMarker("Circle")
        lp.lines[i].symbol.size = 3

    lp.xValueAxis.labels.fontSize = 7
    lp.yValueAxis.labels.fontSize = 7
    lp.yValueAxis.valueMin = 0

    d.add(lp)

    # Legend
    leg = Legend()
    leg.x = 60
    leg.y = height - 12
    leg.fontSize = 7
    leg.alignment = "right"
    leg.columnMaximum = 1
    leg.dx = 8
    leg.dy = 6
    leg.dxTextSpace = 4
    for i, n in enumerate(names):
        clr = (clr_map or {}).get(n.lower(), CHART_PALETTE[i % len(CHART_PALETTE)])
        leg.colorNamePairs.append((clr, n.title()))
    d.add(leg)

    if title:
        d.add(String(width / 2, height - 8, title, textAnchor="middle",
                     fontSize=9, fontName="Helvetica-Bold", fillColor=BRAND_DARK))
    return d


def _stacked_sentiment_pie(counts: dict, title: str = "Sentiment Distribution") -> Drawing:
    clr_map = {"positive": POSITIVE_CLR, "neutral": NEUTRAL_CLR, "negative": NEGATIVE_CLR}
    return _pie_chart(counts, title=title, clr_map=clr_map)


def _two_chart_row(left_drawing, right_drawing):
    """Place two drawings side by side via a table."""
    t = Table([[left_drawing, right_drawing]],
              colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


# =============================================================================
# Header / footer
# =============================================================================

def _draw_header_footer(canvas, doc, title="NITDA-SMTAP Report"):
    canvas.saveState()
    header_y = PAGE_H - 1.5 * cm

    if os.path.isfile(NITDA_LOGO_PATH):
        try:
            logo_h = 0.8 * cm
            img = ImageReader(NITDA_LOGO_PATH)
            iw, ih = img.getSize()
            logo_w = logo_h * (iw / ih)
            canvas.drawImage(NITDA_LOGO_PATH, 2 * cm, header_y - 0.1 * cm,
                             width=logo_w, height=logo_h,
                             preserveAspectRatio=True, mask="auto")
            text_x = 2 * cm + logo_w + 3 * mm
        except Exception:
            text_x = 2 * cm
    else:
        text_x = 2 * cm

    canvas.setFont("Helvetica-Bold", 7)
    canvas.setFillColor(NITDA_GREEN)
    canvas.drawString(text_x, header_y + 1.5 * mm, "NITDA-SMTAP")
    canvas.setFont("Helvetica", 6)
    canvas.setFillColor(NITDA_GREY)
    canvas.drawString(text_x, header_y - 1.5 * mm, title[:80])

    canvas.setStrokeColor(NITDA_GREEN)
    canvas.setLineWidth(1.5)
    canvas.line(2 * cm, header_y - 4 * mm, PAGE_W - 2 * cm, header_y - 4 * mm)

    footer_y = 1.4 * cm
    canvas.setStrokeColor(NITDA_GREEN)
    canvas.setLineWidth(0.75)
    canvas.line(2 * cm, footer_y + 2 * mm, PAGE_W - 2 * cm, footer_y + 2 * mm)
    canvas.setFont("Helvetica", 6.5)
    canvas.setFillColor(NITDA_GREY)
    canvas.drawString(2 * cm, footer_y - 2 * mm,
                      f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    canvas.drawCentredString(PAGE_W / 2, footer_y - 2 * mm,
                             "NITDA Social Media Trends Analytics Platform")
    canvas.drawRightString(PAGE_W - 2 * cm, footer_y - 2 * mm,
                           f"Page {doc.page}")
    canvas.restoreState()


# =============================================================================
# PUBLIC API
# =============================================================================

def generate_pdf(content: dict) -> bytes:
    buf = io.BytesIO()
    sty = _build_styles()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2.5 * cm, bottomMargin=2 * cm)

    title = content.get("title", "NITDA-SMTAP Report")
    story: list = []

    # -- Masthead --
    if os.path.isfile(NITDA_LOGO_PATH):
        try:
            img = ImageReader(NITDA_LOGO_PATH)
            iw, ih = img.getSize()
            lh = 2.2 * cm
            logo = Image(NITDA_LOGO_PATH, width=lh * (iw / ih), height=lh)
            logo.hAlign = "CENTER"
            story.append(logo)
            story.append(Spacer(1, 3 * mm))
        except Exception:
            pass

    story.append(Paragraph(PLATFORM_TITLE, sty["PlatformTitle"]))
    story.append(Spacer(1, 2 * mm))
    story.append(_green_divider())

    # -- Title & subtitle --
    story.append(Paragraph(_esc(title), sty["ReportTitle"]))
    md = content.get("_metadata", {})
    gen_at = md.get("generated_at", "")
    if gen_at:
        try:
            gen_at = datetime.fromisoformat(gen_at).strftime("%B %d, %Y at %H:%M")
        except Exception:
            pass
    parts = []
    tmpl = md.get("template", "")
    if tmpl:
        parts.append(tmpl.replace("_", " ").title())
    if gen_at:
        parts.append(f"Generated: {gen_at}")
    if md.get("generated_by"):
        parts.append(f"By: {md['generated_by']}")
    if parts:
        story.append(Paragraph(_esc(" | ".join(parts)), sty["ReportSubtitle"]))
    story.append(_divider())

    # -- Dispatch --
    renderer = {
        "session_summary": _render_session_summary,
        "signal_analysis": _render_signal_analysis,
        "sentiment_report": _render_sentiment_report,
        "trend_report": _render_trend_report,
    }.get(tmpl, _render_generic)
    renderer(story, content, sty)

    doc.build(story,
              onFirstPage=lambda c, d: _draw_header_footer(c, d, title),
              onLaterPages=lambda c, d: _draw_header_footer(c, d, title))
    return buf.getvalue()


# =============================================================================
# SESSION SUMMARY renderer
# =============================================================================

def _render_session_summary(story, c, sty):
    # Session details
    sess = c.get("session", {})
    if sess:
        story.append(Paragraph("Session Details", sty["Section"]))
        rows = [
            ["Name", _s(sess.get("name"))],
            ["Description", _trunc(_s(sess.get("description")), 200)],
            ["Flow Type", _s(sess.get("flow_type"))],
            ["Status", _s(sess.get("status"))],
            ["Created", _s(sess.get("created_at"))],
            ["Started", _s(sess.get("started_at"))],
            ["Completed", _s(sess.get("completed_at"))],
        ]
        story.append(_table(["Field", "Value"], rows,
                            col_widths=[CONTENT_W * 0.25, CONTENT_W * 0.75], sty=sty))

    # Key metrics
    m = c.get("metrics", {})
    if m:
        story.append(Paragraph("Key Metrics", sty["Section"]))
        story.append(_metric_cards([
            ("Articles", m.get("article_count", 0)),
            ("Social Posts", m.get("post_count", 0)),
            ("Signals", m.get("signal_count", 0)),
            ("Enrichments", m.get("enrichment_count", 0)),
        ], sty))

    # Engagement summary
    eng = c.get("engagement", {})
    if eng and eng.get("post_count"):
        story.append(Spacer(1, 3 * mm))
        story.append(_metric_cards([
            ("Total Likes", eng.get("likes", 0)),
            ("Total Shares", eng.get("shares", 0)),
            ("Total Comments", eng.get("comments", 0)),
            ("Avg / Post", eng.get("avg_per_post", 0)),
        ], sty))

    # Platform pie + Sentiment pie side by side
    plat = c.get("platform_breakdown", {})
    sent = c.get("sentiment")
    if plat or sent:
        story.append(Paragraph("Distribution Overview", sty["Section"]))
        hw = CONTENT_W / 2
        left = _pie_chart(plat, "Platform Distribution", width=hw, height=180) if plat else Drawing(hw, 180)
        if sent and isinstance(sent, dict):
            bd = sent.get("breakdown", {})
            right = _stacked_sentiment_pie(bd) if bd else Drawing(hw, 180)
        else:
            right = Drawing(hw, 180)
        story.append(_two_chart_row(left, right))

    # Platform engagement table
    pe = c.get("platform_engagement", [])
    if pe:
        story.append(Paragraph("Platform Engagement", sty["Section"]))
        story.append(_table(
            ["Platform", "Posts", "Likes", "Shares", "Comments", "Total"],
            [[_s(p.get("platform")), _n(p.get("posts")), _n(p.get("likes")),
              _n(p.get("shares")), _n(p.get("comments")), _n(p.get("total"))]
             for p in pe],
            sty=sty,
        ))

    # Daily volume bar chart
    dv = c.get("daily_volume", [])
    if dv:
        story.append(Paragraph("Daily Post Volume", sty["Section"]))
        story.append(_bar_chart(dv, "date", "posts",
                                title="Posts Per Day", width=CONTENT_W))

    # Hourly distribution bar chart
    hd = c.get("hourly_distribution", [])
    if hd and any(h.get("posts", 0) for h in hd):
        story.append(Paragraph("Hourly Activity Distribution", sty["Section"]))
        story.append(_bar_chart(hd, "hour", "posts",
                                title="Posts by Hour of Day", width=CONTENT_W,
                                color=colors.HexColor("#2196F3")))

    # Top hashtags
    th = c.get("top_hashtags", [])
    if th:
        story.append(Paragraph("Top Hashtags", sty["Section"]))
        story.append(_horizontal_bar(th[:12], "hashtag", "count",
                                     title="Most Frequent Hashtags", width=CONTENT_W,
                                     color=colors.HexColor("#FF9800")))

    # Top authors
    _render_authors_section(story, c.get("top_authors", []), sty)

    # Signals table
    sigs = c.get("signals", [])
    if sigs:
        story.append(Paragraph("Signals Overview", sty["Section"]))
        story.append(_table(
            ["Keyword", "Hashtag", "Source", "Sentiment", "Score", "Posts"],
            [[_s(s.get("keyword")), _s(s.get("hashtag")), _s(s.get("source")),
              _s(s.get("sentiment")), _s(s.get("relevance_score")),
              _n(s.get("post_count"))] for s in sigs],
            sty=sty,
        ))

    # Narratives
    narr = c.get("narratives")
    if narr:
        story.append(Paragraph("Narrative Analysis", sty["Section"]))
        for n in (narr.get("dominant_narratives") or [])[:5]:
            txt = n.get("narrative", n) if isinstance(n, dict) else n
            story.append(Paragraph(f"&bull; {_esc(_s(txt))}", sty["Body"]))
        themes = narr.get("themes") or []
        if themes:
            story.append(Paragraph("Themes", sty["Sub"]))
            for t in themes[:8]:
                if isinstance(t, dict):
                    story.append(Paragraph(
                        f"&bull; <b>{_esc(_s(t.get('theme', t.get('name', ''))))}</b> "
                        f"— prevalence: {_esc(_s(t.get('prevalence', t.get('score', ''))))}",
                        sty["Body"]))
                else:
                    story.append(Paragraph(f"&bull; {_esc(_s(t))}", sty["Body"]))

    # News articles
    na = c.get("news_articles", [])
    if na:
        story.append(Paragraph("News Articles", sty["Section"]))
        story.append(_table(
            ["Title", "Source", "Category", "Published"],
            [[_trunc(_s(a.get("title")), 60), _s(a.get("source")),
              _s(a.get("category")), _s(a.get("published_at"))] for a in na],
            col_widths=[CONTENT_W * 0.45, CONTENT_W * 0.2, CONTENT_W * 0.15, CONTENT_W * 0.2],
            sty=sty,
        ))

    # News sources / categories charts
    ns = c.get("news_sources", [])
    nc = c.get("news_categories", [])
    if ns or nc:
        story.append(Paragraph("News Source Analysis", sty["Section"]))
        hw = CONTENT_W / 2
        left = _horizontal_bar(ns[:8], "source", "articles",
                               title="Top News Sources", width=hw) if ns else Drawing(hw, 40)
        right = _pie_chart(
            {d["category"]: d["articles"] for d in nc[:8]},
            title="Article Categories", width=hw,
        ) if nc else Drawing(hw, 40)
        story.append(_two_chart_row(left, right))

    # Enrichment
    enr = c.get("enrichment", {})
    if enr and (enr.get("total_profiles") or enr.get("total_threads")):
        story.append(Paragraph("Enrichment Summary", sty["Section"]))
        story.append(_metric_cards([
            ("Profiles Scraped", enr.get("total_profiles", 0)),
            ("Verified Profiles", enr.get("verified_profiles", 0)),
            ("Threads Scraped", enr.get("total_threads", 0)),
            ("Total Replies", enr.get("thread_stats", {}).get("total_replies", 0)),
        ], sty))
        inf = enr.get("top_influencers", [])
        if inf:
            story.append(Paragraph("Top Influencers", sty["Sub"]))
            story.append(_table(
                ["Username", "Platform", "Followers", "Verified", "Influence"],
                [[_s(i.get("username")), _s(i.get("platform")),
                  _n(i.get("followers")), "Yes" if i.get("verified") else "No",
                  _s(i.get("influence_score"))] for i in inf],
                sty=sty,
            ))

    # Top posts
    _render_posts_table(story, c.get("top_posts", []), sty)

    # Flow execution
    fl = c.get("flow")
    if fl:
        story.append(Paragraph("Flow Execution", sty["Section"]))
        rows = [
            ["Flow Type", _s(fl.get("flow_type"))],
            ["Status", _s(fl.get("status"))],
            ["Progress", f"{fl.get('progress', 0)}%"],
            ["Duration", f"{fl.get('duration_seconds', 0)}s"],
            ["Started", _s(fl.get("started_at"))],
            ["Completed", _s(fl.get("completed_at"))],
        ]
        if fl.get("error_message"):
            rows.append(["Error", _trunc(_s(fl.get("error_message")), 200)])
        story.append(_table(["Field", "Value"], rows,
                            col_widths=[CONTENT_W * 0.25, CONTENT_W * 0.75], sty=sty))


# =============================================================================
# SIGNAL ANALYSIS renderer
# =============================================================================

def _render_signal_analysis(story, c, sty):
    sig = c.get("signal", {})
    if sig:
        story.append(Paragraph("Signal Details", sty["Section"]))
        rows = [
            ["Keyword", _s(sig.get("keyword"))],
            ["Hashtag", _s(sig.get("display_hashtag"))],
            ["Source", _s(sig.get("source"))],
            ["Status", _s(sig.get("status"))],
            ["Relevance Score", _s(sig.get("relevance_score"))],
            ["Created", _s(sig.get("created_at"))],
        ]
        story.append(_table(["Field", "Value"], rows,
                            col_widths=[CONTENT_W * 0.3, CONTENT_W * 0.7], sty=sty))

    # Stats cards
    stats = c.get("statistics", {})
    eng = c.get("engagement", {})
    if stats or eng:
        story.append(Paragraph("Engagement Overview", sty["Section"]))
        story.append(_metric_cards([
            ("Posts", stats.get("post_count", eng.get("post_count", 0))),
            ("Total Engagement", eng.get("total", stats.get("total_engagement", 0))),
            ("Avg / Post", eng.get("avg_per_post", stats.get("average_engagement", 0))),
            ("Likes", eng.get("likes", 0)),
            ("Shares", eng.get("shares", 0)),
        ], sty))

    # Sentiment pie + Platform pie
    sent = c.get("sentiment", {})
    pe = c.get("platform_engagement", [])
    if sent or pe:
        story.append(Paragraph("Analysis Charts", sty["Section"]))
        hw = CONTENT_W / 2
        left = _stacked_sentiment_pie(sent.get("breakdown", {})) if sent and sent.get("breakdown") else Drawing(hw, 180)
        plat_data = {p["platform"]: p["total"] for p in pe} if pe else {}
        right = _pie_chart(plat_data, "Platform Engagement", width=hw) if plat_data else Drawing(hw, 180)
        story.append(_two_chart_row(left, right))

    # Daily volume
    dv = c.get("daily_volume", [])
    if dv:
        story.append(Paragraph("Daily Post Volume", sty["Section"]))
        story.append(_bar_chart(dv, "date", "posts", title="Posts Per Day", width=CONTENT_W))

    # Hourly distribution
    hd = c.get("hourly_distribution", [])
    if hd and any(h.get("posts", 0) for h in hd):
        story.append(Paragraph("Hourly Activity", sty["Section"]))
        story.append(_bar_chart(hd, "hour", "posts", title="Posts by Hour of Day",
                                width=CONTENT_W, color=colors.HexColor("#2196F3")))

    # Top hashtags + mentions
    th = c.get("top_hashtags", [])
    tm = c.get("top_mentions", [])
    if th or tm:
        story.append(Paragraph("Hashtags & Mentions", sty["Section"]))
        hw = CONTENT_W / 2
        left = _horizontal_bar(th[:10], "hashtag", "count", title="Top Hashtags",
                               width=hw, color=colors.HexColor("#FF9800")) if th else Drawing(hw, 40)
        right = _horizontal_bar(tm[:10], "mention", "count", title="Top Mentions",
                                width=hw, color=colors.HexColor("#9C27B0")) if tm else Drawing(hw, 40)
        story.append(_two_chart_row(left, right))

    # Top authors
    _render_authors_section(story, c.get("top_authors", []), sty)

    # Enrichment
    enr = c.get("enrichment", {})
    inf = enr.get("top_influencers", []) if enr else []
    if inf:
        story.append(Paragraph("Influencer Profiles", sty["Section"]))
        story.append(_table(
            ["Username", "Platform", "Followers", "Verified", "Influence"],
            [[_s(i.get("username")), _s(i.get("platform")),
              _n(i.get("followers")), "Yes" if i.get("verified") else "No",
              _s(i.get("influence_score"))] for i in inf],
            sty=sty,
        ))

    # Top posts
    _render_posts_table(story, c.get("top_posts", []), sty)


# =============================================================================
# SENTIMENT REPORT renderer
# =============================================================================

def _render_sentiment_report(story, c, sty):
    summary = c.get("summary", {})
    dominant = c.get("dominant_sentiment")

    # Overview cards
    if summary:
        story.append(Paragraph("Overview", sty["Section"]))
        counts = summary.get("counts", {})
        cards = [("Total Analyzed", summary.get("total_analyzed", 0))]
        for k, v in counts.items():
            cards.append((k.title(), v))
        if summary.get("ai_confidence"):
            cards.append(("AI Confidence", f"{summary['ai_confidence']:.0%}"))
        story.append(_metric_cards(cards, sty))

    if dominant:
        story.append(Spacer(1, 3 * mm))
        story.append(Paragraph(
            f"Dominant Sentiment: <b>{_esc(str(dominant).title())}</b>", sty["Body"]))

    # AI summary
    ai_summary = summary.get("ai_summary", "")
    if ai_summary:
        story.append(Spacer(1, 2 * mm))
        story.append(Paragraph(f"<i>{_esc(_trunc(ai_summary, 500))}</i>", sty["Body"]))

    # Sentiment pie + Engagement by sentiment
    counts = summary.get("counts", {})
    ebs = c.get("engagement_by_sentiment", {})
    if counts or ebs:
        story.append(Paragraph("Sentiment Analysis", sty["Section"]))
        hw = CONTENT_W / 2
        left = _stacked_sentiment_pie(counts) if counts else Drawing(hw, 180)
        if ebs:
            ebs_data = {k.title(): v.get("total", 0) for k, v in ebs.items() if v.get("total")}
            right = _pie_chart(ebs_data, "Engagement by Sentiment", width=hw,
                               clr_map=SENTIMENT_CLR_MAP) if ebs_data else Drawing(hw, 180)
        else:
            right = Drawing(hw, 180)
        story.append(_two_chart_row(left, right))

    # Percentages table
    pct = summary.get("percentages", {})
    if pct:
        story.append(Paragraph("Sentiment Percentages", sty["Sub"]))
        story.append(_table(
            ["Sentiment", "Count", "Percentage"],
            [[k.title(), _n(counts.get(k, 0)), f"{v}%"] for k, v in pct.items()],
            col_widths=[CONTENT_W * 0.33] * 3, sty=sty,
        ))

    # Engagement by sentiment table
    if ebs:
        story.append(Paragraph("Engagement by Sentiment", sty["Section"]))
        story.append(_table(
            ["Sentiment", "Posts", "Likes", "Shares", "Comments", "Total Engagement"],
            [[k.title(), _n(v.get("post_count")), _n(v.get("likes")),
              _n(v.get("shares")), _n(v.get("comments")), _n(v.get("total"))]
             for k, v in ebs.items()],
            sty=sty,
        ))

    # Daily sentiment trend line chart
    dst = c.get("daily_sentiment_trend", [])
    if dst:
        story.append(Paragraph("Daily Sentiment Trend", sty["Section"]))
        series = {"positive": [], "neutral": [], "negative": []}
        for i, day in enumerate(dst):
            for s in series:
                series[s].append((i, day.get(s, 0)))
        story.append(_line_chart(series, title="Sentiment Over Time",
                                 width=CONTENT_W, clr_map=SENTIMENT_CLR_MAP))

    # Per-signal sentiment table
    ss = c.get("signal_sentiments", [])
    if ss:
        story.append(Paragraph("Per-Signal Sentiment", sty["Section"]))
        story.append(_table(
            ["Keyword", "Sentiment", "Confidence", "Relevance", "Posts"],
            [[_s(s.get("keyword")), _s(s.get("sentiment")),
              _s(s.get("confidence")), _s(s.get("relevance_score")),
              _n(s.get("post_count"))] for s in ss],
            sty=sty,
        ))

    # Sample posts
    sp = c.get("sample_posts", {})
    if sp:
        story.append(Paragraph("Sample Posts by Sentiment", sty["Section"]))
        for sentiment, posts in sp.items():
            if not posts:
                continue
            story.append(Paragraph(f"{_esc(str(sentiment).title())} Posts", sty["Sub"]))
            story.append(_table(
                ["Author", "Platform", "Signal", "Content", "Engagement"],
                [[_s(p.get("author")), _s(p.get("platform", "")),
                  _s(p.get("signal")), _trunc(_s(p.get("content")), 70),
                  _n(p.get("engagement", 0))] for p in posts],
                col_widths=[CONTENT_W * 0.12, CONTENT_W * 0.1, CONTENT_W * 0.13,
                            CONTENT_W * 0.5, CONTENT_W * 0.15],
                sty=sty,
            ))


# =============================================================================
# TREND REPORT renderer
# =============================================================================

def _render_trend_report(story, c, sty):
    period = c.get("period", {})
    if period:
        story.append(Paragraph("Report Period", sty["Section"]))
        story.append(Paragraph(
            f"{_esc(_s(period.get('start_date')))} to {_esc(_s(period.get('end_date')))} "
            f"({_esc(_s(period.get('days')))} days)", sty["Body"]))

    # Summary cards
    summary = c.get("summary", {})
    eng = c.get("engagement", {})
    if summary or eng:
        story.append(Spacer(1, 3 * mm))
        cards = [
            ("Signals", summary.get("total_signals", 0)),
            ("Posts", summary.get("total_posts", eng.get("post_count", 0))),
            ("Articles", summary.get("total_articles", 0)),
            ("Total Engagement", eng.get("total", 0)),
            ("Avg Engagement", eng.get("avg_per_post", 0)),
        ]
        story.append(_metric_cards(cards, sty))

    # Daily volume bar chart
    dv = c.get("daily_volume", [])
    if dv:
        story.append(Paragraph("Daily Post Volume", sty["Section"]))
        story.append(_bar_chart(dv, "date", "posts", title="Posts Per Day", width=CONTENT_W))

    # Sentiment trend line chart
    st = c.get("sentiment_trends", [])
    if st:
        story.append(Paragraph("Sentiment Trends", sty["Section"]))
        series = {"positive": [], "neutral": [], "negative": []}
        for i, day in enumerate(st):
            for s in series:
                series[s].append((i, day.get(s, 0)))
        story.append(_line_chart(series, title="Sentiment Over Time",
                                 width=CONTENT_W, clr_map=SENTIMENT_CLR_MAP))

    # Platform engagement pie + Hourly bar side by side
    pe = c.get("platform_engagement", [])
    hd = c.get("hourly_distribution", [])
    if pe or hd:
        story.append(Paragraph("Activity Patterns", sty["Section"]))
        hw = CONTENT_W / 2
        plat_data = {p["platform"]: p["total"] for p in pe} if pe else {}
        left = _pie_chart(plat_data, "Platform Engagement", width=hw) if plat_data else Drawing(hw, 180)
        right = _bar_chart(hd, "hour", "posts", title="Hourly Distribution",
                           width=hw, height=180,
                           color=colors.HexColor("#2196F3")) if hd and any(h.get("posts") for h in hd) else Drawing(hw, 180)
        story.append(_two_chart_row(left, right))

    # Trending signals table
    trending = c.get("trending_signals", [])
    if trending:
        story.append(Paragraph("Trending Signals", sty["Section"]))
        story.append(_table(
            ["Keyword", "Hashtag", "Source", "Posts", "Relevance"],
            [[_s(s.get("keyword")), _s(s.get("hashtag")), _s(s.get("source")),
              _n(s.get("post_count", 0)), _s(s.get("relevance_score"))]
             for s in trending],
            sty=sty,
        ))

    # Keyword trends (up/down/stable/new)
    kt = c.get("keyword_trends", [])
    if kt:
        story.append(Paragraph("Keyword Trends", sty["Section"]))
        story.append(_table(
            ["Keyword", "Hashtag", "Count", "Trend", "Relevance"],
            [[_s(k.get("keyword")), _s(k.get("hashtag")), _n(k.get("count")),
              _s(k.get("trend")), _s(k.get("relevance_score"))]
             for k in kt],
            sty=sty,
        ))

    # Top hashtags
    th = c.get("top_hashtags", [])
    if th:
        story.append(Paragraph("Top Hashtags", sty["Section"]))
        story.append(_horizontal_bar(th[:12], "hashtag", "count",
                                     title="Most Frequent Hashtags", width=CONTENT_W,
                                     color=colors.HexColor("#FF9800")))

    # Top authors
    _render_authors_section(story, c.get("top_authors", []), sty)

    # News sources / categories
    ns = c.get("news_sources", [])
    nc = c.get("news_categories", [])
    if ns or nc:
        story.append(Paragraph("News Analysis", sty["Section"]))
        hw = CONTENT_W / 2
        left = _horizontal_bar(ns[:8], "source", "articles",
                               title="Top News Sources", width=hw) if ns else Drawing(hw, 40)
        right = _pie_chart(
            {d["category"]: d["articles"] for d in nc[:8]},
            title="Article Categories", width=hw,
        ) if nc else Drawing(hw, 40)
        story.append(_two_chart_row(left, right))


# =============================================================================
# GENERIC fallback
# =============================================================================

def _render_generic(story, c, sty):
    for key, value in c.items():
        if key.startswith("_"):
            continue
        story.append(Paragraph(_esc(key.replace("_", " ").title()), sty["Section"]))
        if isinstance(value, dict):
            rows = [[k, _trunc(str(v), 100)] for k, v in value.items()]
            story.append(_table(["Key", "Value"], rows,
                                col_widths=[CONTENT_W * 0.3, CONTENT_W * 0.7], sty=sty))
        elif isinstance(value, list) and value:
            if isinstance(value[0], dict):
                headers = list(value[0].keys())
                rows = [[_trunc(str(item.get(h, "")), 60) for h in headers] for item in value]
                story.append(_table(headers, rows, sty=sty))
            else:
                for item in value:
                    story.append(Paragraph(f"&bull; {_esc(_s(item))}", sty["Body"]))
        else:
            story.append(Paragraph(_esc(value), sty["Body"]))


# =============================================================================
# Shared sub-renderers
# =============================================================================

def _render_posts_table(story, posts, sty):
    if not posts:
        return
    story.append(Paragraph("Top Posts by Engagement", sty["Section"]))
    rows = []
    for p in posts:
        eng = p.get("engagement", {})
        if isinstance(eng, dict):
            total = eng.get("total", 0)
            likes = eng.get("likes", 0)
        else:
            total = eng
            likes = 0
        rows.append([
            _s(p.get("platform")),
            _s(p.get("author")),
            _trunc(_s(p.get("content")), 70),
            _n(likes),
            _n(total),
        ])
    story.append(_table(
        ["Platform", "Author", "Content", "Likes", "Engagement"],
        rows,
        col_widths=[CONTENT_W * 0.1, CONTENT_W * 0.13, CONTENT_W * 0.47,
                    CONTENT_W * 0.12, CONTENT_W * 0.18],
        sty=sty,
    ))


def _render_authors_section(story, authors, sty):
    if not authors:
        return
    story.append(Paragraph("Top Authors by Engagement", sty["Section"]))

    # Chart
    story.append(_horizontal_bar(
        authors[:10], "username", "total_engagement",
        title="Author Engagement Ranking", width=CONTENT_W,
        color=NITDA_GREEN,
    ))

    # Table
    story.append(Spacer(1, 2 * mm))
    story.append(_table(
        ["Username", "Display Name", "Platform", "Posts", "Engagement", "Avg/Post"],
        [[_s(a.get("username")), _trunc(_s(a.get("display_name")), 20),
          _s(a.get("platform")), _n(a.get("post_count")),
          _n(a.get("total_engagement")), _n(a.get("avg_engagement"))]
         for a in authors],
        sty=sty,
    ))
