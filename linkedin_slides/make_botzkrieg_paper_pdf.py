"""
Typeset concepts/botzkrieg-economics.md as a LinkedIn document post.

    python3 linkedin_slides/make_botzkrieg_paper_pdf.py

Output: linkedin_slides/botzkrieg_economics_paper.pdf
Page 1 is a thesis card; the rest is the paper, in the house style used by
the carousels in this folder. 4:5 portrait pages, which is what LinkedIn's
document viewer reads best on a phone.

The renderer handles the subset of Markdown the paper actually uses:
headings, paragraphs, bullet and numbered lists, pipe tables, indented
code blocks, rules, and inline **bold** / *italic* / `code`.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, KeepTogether,
                                PageBreak, HRFlowable, XPreformatted)

HERE = Path(__file__).parent
SRC = HERE.parent / "concepts" / "botzkrieg-economics.md"
OUT = HERE / "botzkrieg_economics_paper.pdf"
FONTS = Path("/usr/local/share/fonts/lato-fonts")

PAGE_W, PAGE_H = 612, 765           # 4:5 portrait
MARGIN = 54

PAPER = colors.HexColor("#f7f7f2")
CARD = colors.HexColor("#efeee7")
INK = colors.HexColor("#16182b")
INK2 = colors.HexColor("#3f4450")
MUTED = colors.HexColor("#8a8984")
ACCENT = colors.HexColor("#8b1a2b")
LINE = colors.HexColor("#dedcd2")
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

for name, fn in (("Lato", "Lato-Regular.ttf"), ("Lato-B", "Lato-Bold.ttf"),
                 ("Lato-I", "Lato-Italic.ttf"), ("Lato-BI", "Lato-BoldItalic.ttf"),
                 ("Lato-K", "Lato-Black.ttf")):
    pdfmetrics.registerFont(TTFont(name, FONTS / fn))
# the formula blocks are column-aligned, so they need a fixed-pitch face
pdfmetrics.registerFont(TTFont(
    "Mono", "/usr/share/fonts/liberation-mono/LiberationMono-Regular.ttf"))
pdfmetrics.registerFontFamily("Lato", normal="Lato", bold="Lato-B",
                              italic="Lato-I", boldItalic="Lato-BI")

S = dict(
    h1=ParagraphStyle("h1", fontName="Lato-K", fontSize=23, leading=27,
                      textColor=INK, spaceBefore=4, spaceAfter=10),
    h2=ParagraphStyle("h2", fontName="Lato-K", fontSize=14.5, leading=18,
                      textColor=INK, spaceBefore=16, spaceAfter=7),
    body=ParagraphStyle("body", fontName="Lato", fontSize=10.3, leading=15.4,
                        textColor=INK2, spaceAfter=8, alignment=TA_LEFT),
    bullet=ParagraphStyle("bullet", fontName="Lato", fontSize=10.3, leading=15.4,
                          textColor=INK2, spaceAfter=5, leftIndent=15,
                          bulletIndent=3),
    code=ParagraphStyle("code", fontName="Mono", fontSize=8.4, leading=12.6,
                        textColor=ACCENT, leftIndent=16, spaceBefore=3,
                        spaceAfter=3),
    cell=ParagraphStyle("cell", fontName="Lato", fontSize=8.9, leading=12.4,
                        textColor=INK2),
    cellh=ParagraphStyle("cellh", fontName="Lato-B", fontSize=8.9, leading=12.4,
                         textColor=INK),
    eyebrow=ParagraphStyle("eyebrow", fontName="Lato-B", fontSize=10,
                           leading=13, textColor=colors.HexColor("#5b6472"),
                           spaceAfter=10),
    deck=ParagraphStyle("deck", fontName="Lato", fontSize=12.4, leading=18.4,
                        textColor=INK2, spaceAfter=10),
    kicker=ParagraphStyle("kicker", fontName="Lato-B", fontSize=12.6,
                          leading=18, textColor=ACCENT, spaceAfter=9),
    tnum=ParagraphStyle("tnum", fontName="Lato-K", fontSize=11, leading=15,
                        textColor=ACCENT),
    titem=ParagraphStyle("titem", fontName="Lato", fontSize=11, leading=15.6,
                         textColor=INK2),
    foot=ParagraphStyle("foot", fontName="Lato", fontSize=8.4, leading=11,
                        textColor=MUTED, alignment=TA_CENTER),
)


# ----------------------------------------------------------------- inline md
def inline(text: str) -> str:
    text = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*([^*]+?)\*(?![\w*])", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+?)`", r'<font name="Lato-B" color="#8b1a2b">\1</font>',
                  text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", text)
    return text


def table_flowable(rows, width):
    head, body = rows[0], rows[1:]
    data = [[Paragraph(inline(c), S["cellh"]) for c in head]]
    data += [[Paragraph(inline(c), S["cell"]) for c in r] for r in body]
    ncol = len(head)
    first = min(0.40, max(0.22, 1.6 / ncol))
    widths = [width * first] + [width * (1 - first) / (ncol - 1)] * (ncol - 1)
    t = Table(data, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), CARD),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, LINE),
        ("LINEBELOW", (0, 1), (-1, -2), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


# ------------------------------------------------------------------ markdown
def parse(md: str, width: float):
    flow, lines, i = [], md.split("\n"), 0
    para: list[str] = []

    def flush():
        nonlocal para
        if para:
            flow.append(Paragraph(inline(" ".join(para)), S["body"]))
            para = []

    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()

        if not stripped:
            flush(); i += 1; continue

        if stripped.startswith("# "):                       # title -> handled
            flush(); i += 1; continue

        if stripped.startswith("## "):
            flush()
            flow.append(Paragraph(inline(stripped[3:]), S["h2"]))
            i += 1; continue

        if stripped == "---":
            flush()
            flow.append(Spacer(1, 6))
            flow.append(HRFlowable(width="100%", thickness=0.6, color=LINE))
            flow.append(Spacer(1, 6))
            i += 1; continue

        if stripped.startswith("|"):                        # pipe table
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            flow.append(Spacer(1, 3))
            flow.append(table_flowable(rows, width))
            flow.append(Spacer(1, 9))
            continue

        if ln.startswith("    ") and stripped:              # code block
            flush()
            block = []
            while i < len(lines) and (lines[i].startswith("    ") or not lines[i].strip()):
                if lines[i].strip():
                    block.append(lines[i][4:].rstrip())
                elif block and i + 1 < len(lines) and lines[i + 1].startswith("    "):
                    block.append("")
                else:
                    break
                i += 1
            flow.append(Spacer(1, 2))
            flow.append(XPreformatted("\n".join(
                inline(b) if b else " " for b in block), S["code"]))
            flow.append(Spacer(1, 7))
            continue

        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            flush()
            body = [m.group(2)]
            i += 1
            while i < len(lines) and lines[i].startswith("   ") and lines[i].strip():
                body.append(lines[i].strip()); i += 1
            flow.append(Paragraph(inline(" ".join(body)), S["bullet"],
                                  bulletText=f"{m.group(1)}."))
            continue

        if stripped.startswith("- "):
            flush()
            body = [stripped[2:]]
            i += 1
            while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() \
                    and not lines[i].strip().startswith("- "):
                body.append(lines[i].strip()); i += 1
            flow.append(Paragraph(inline(" ".join(body)), S["bullet"],
                                  bulletText="•"))
            continue

        para.append(stripped)
        i += 1

    flush()
    return flow


# -------------------------------------------------------------- thesis card
THESIS = [
    ("The objective is a min().",
     "Ground taken = the slowest of four stations: rail, haul, the grey-zone "
     "last mile, and the force to hold what you take. Money spent on any other "
     "station returns exactly zero."),
    ("The binding station is force, not logistics.",
     "Across six axes and seven scenarios the last mile never binds. Robot "
     "convoys and escort swarms buy 0 km² over 26 weeks."),
    ("So the robot programme that matters is the one that holds ground.",
     "Advancing 12.9 km on a 13.4-km wedge creates 25.7 km of new flank — a "
     "2.9× holding bill. Cut troops-per-km and depth becomes affordable; "
     "otherwise the offensive culminates on schedule."),
    ("Every lever has an interior optimum.",
     "Convoy packet size scales with the square root of convoy value. The "
     "operating window ends when the next hour's expected loss exceeds what it "
     "delivers. Interceptors are priced per threat class, not bought as a line "
     "item."),
    ("Impose cost on the enemy's constraint, not his cheapest input.",
     "You cannot out-buy a drone factory at $600 an airframe. What is scarce "
     "is operator crews and ISR dwell, so the metric is operator-hours denied "
     "per ton delivered."),
    ("The weapon is the loop, not the hardware.",
     "Measure the four stations, elevate the lowest, expect counter-adaptation, "
     "re-measure. You win when your re-optimisation cycle is shorter than their "
     "counter-adaptation cycle."),
    ("Which is why the lines hold where they are.",
     "Both sides are force-limited. Ground moves only when forward rail repair, "
     "a fall in holding density, and a working loop arrive together."),
]


def thesis_card(width):
    flow = [Paragraph("THESIS", S["eyebrow"]),
            Paragraph("Botzkrieg economics", S["h1"]),
            Paragraph("Ground is not retaken by manoeuvre any more. It is retaken "
                      "by whichever side holds the cheapest exchange rate across "
                      "every station of the sustainment line at once — and the "
                      "side that runs that as a closed loop takes ground from the "
                      "side that runs it as a procurement list.", S["deck"]),
            HRFlowable(width="100%", thickness=0.6, color=LINE),
            Spacer(1, 12)]
    for n, (head, body) in enumerate(THESIS, 1):
        flow.append(KeepTogether([
            Table([[Paragraph(f"{n}", S["tnum"]),
                    Paragraph(f"<b>{inline(head)}</b><br/>{inline(body)}",
                              S["titem"])]],
                  colWidths=[20, width - 20], hAlign="LEFT",
                  style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 11)])),
        ]))
    flow.append(Spacer(1, 6))
    flow.append(Paragraph("The paper follows: the formal statement, the "
                          "arithmetic, what it predicts, what to buy in order, "
                          "and the four results that would falsify it.",
                          S["kicker"]))
    return flow


# ------------------------------------------------------------------- render
def page_furniture(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFont("Lato", 8.4)
    canvas.setFillColor(MUTED)
    canvas.drawCentredString(PAGE_W / 2, 26, FOOT)
    if doc.page > 1:
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 34, f"{doc.page}")
        canvas.setFont("Lato-B", 8.4)
        canvas.drawString(MARGIN, PAGE_H - 34, "BOTZKRIEG ECONOMICS")
    canvas.restoreState()


def main():
    md = SRC.read_text(encoding="utf-8")
    # drop the YAML-ish front block between the title and the first rule
    body = md.split("\n---\n", 1)[1] if "\n---\n" in md else md

    width = PAGE_W - 2 * MARGIN
    doc = BaseDocTemplate(str(OUT), pagesize=(PAGE_W, PAGE_H),
                          leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=MARGIN + 8,
                          title="Botzkrieg Economics",
                          author="Connor McSweeney")
    frame = Frame(MARGIN, MARGIN + 8, width, PAGE_H - 2 * MARGIN - 8, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame],
                                       onPage=page_furniture)])

    story = thesis_card(width) + [PageBreak()]
    story += [Paragraph("BOTZKRIEG ECONOMICS", S["eyebrow"]),
              Paragraph("Ground as a cost-exchange problem", S["h1"]),
              Paragraph("Connor McSweeney · 25 November 2026 · CC0 1.0 · "
                        "model: drone_app/lastmile_sim.py", S["body"]),
              HRFlowable(width="100%", thickness=0.6, color=LINE),
              Spacer(1, 10)]
    story += parse(body, width)
    doc.build(story)
    print(f"wrote {OUT.name}  ({OUT.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    sys.exit(main())
