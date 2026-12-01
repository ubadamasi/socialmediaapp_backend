#!/usr/bin/env python3
"""
The Word template every compliance document is built with (templates/reference.docx): pandoc's own reference
document, restyled. Arial throughout (LibreOffice renders it with the metric-compatible Liberation Sans, so the Word
and PDF layouts match), NITDA green headings, bordered tables with a shaded header row, A4 with 2 cm margins, and a
header and footer carrying the engagement reference and "Page X of Y".

    python3 make_reference_docx.py <pandoc-default-reference.docx> <output.docx>
"""
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

GREEN = RGBColor(0x00, 0x66, 0x33)
DARK = RGBColor(0x1F, 0x29, 0x37)
GREY = RGBColor(0x6B, 0x72, 0x80)
FONT = "Arial"
ENGAGEMENT = "NITDA/ITD/DSGF-ENG/NSMTAP/2026"
PROJECT = "NITDA Social Media Trends Analytics Platform (AI), Phase II"


def style_named(doc, name):
    """A style by its displayed name or id. (python-docx's styles[...] lowercases built-in names such as "Heading 1",
    which pandoc's reference document spells capitalised, so the lookup by key fails.)"""
    for style in doc.styles:
        if style.name == name or style.style_id == name.replace(" ", ""):
            return style
    return None


def set_font(style, size=None, bold=None, color=None, italic=None):
    font = style.font
    font.name = FONT
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), FONT)
    for theme_attr in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if fonts.get(qn(theme_attr)) is not None:
            del fonts.attrib[qn(theme_attr)]
    if size is not None:
        font.size = Pt(size)
    if bold is not None:
        font.bold = bold
    if italic is not None:
        font.italic = italic
    if color is not None:
        font.color.rgb = color


def spacing(style, before, after, keep_next=False):
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if keep_next:
        pf.keep_with_next = True


def field(paragraph, instruction):
    """A Word field (PAGE, NUMPAGES): begin, instruction, separator, placeholder result and end, each in its own run
    with the footer's size and colour (LibreOffice ignores a run's formatting when the whole field shares one run)."""
    def run_with(element):
        run = paragraph.add_run()
        run.font.size, run.font.color.rgb, run.font.name = Pt(8), GREY, FONT
        run._r.append(element)
        return run

    def fld_char(kind):
        element = OxmlElement("w:fldChar")
        element.set(qn("w:fldCharType"), kind)
        return element

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    result = OxmlElement("w:t")
    result.text = "1"
    for element in (fld_char("begin"), instr, fld_char("separate"), result, fld_char("end")):
        run_with(element)


def table_style(doc):
    """pandoc gives every table the "Table" style: borders and a shaded, bold header row."""
    style = style_named(doc, "Table")
    if style is None:
        return
    tbl_pr = style.element.find(qn("w:tblPr"))
    if tbl_pr is None:
        tbl_pr = OxmlElement("w:tblPr")
        style.element.append(tbl_pr)
    for old in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "BFC5CC")
        borders.append(element)
    tbl_pr.append(borders)
    margins = OxmlElement("w:tblCellMar")
    for edge, width in (("top", 40), ("bottom", 40), ("left", 80), ("right", 80)):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:w"), str(width))
        element.set(qn("w:type"), "dxa")
        margins.append(element)
    tbl_pr.append(margins)
    # Header row: shaded and bold
    for old in style.element.findall(qn("w:tblStylePr")):
        style.element.remove(old)
    first = OxmlElement("w:tblStylePr")
    first.set(qn("w:type"), "firstRow")
    rpr = OxmlElement("w:rPr")
    bold = OxmlElement("w:b")
    rpr.append(bold)
    first.append(rpr)
    tcpr = OxmlElement("w:tcPr")
    shade = OxmlElement("w:shd")
    shade.set(qn("w:val"), "clear")
    shade.set(qn("w:color"), "auto")
    shade.set(qn("w:fill"), "E6F0EA")
    tcpr.append(shade)
    first.append(tcpr)
    style.element.append(first)


def main(source, target):
    doc = Document(source)

    for name in ("Normal", "Body Text", "First Paragraph", "Compact", "Block Text"):
        style = style_named(doc, name)
        if style is not None:
            set_font(style, size=10)
    for name in ("Body Text", "First Paragraph"):
        style = style_named(doc, name)
        if style is not None:
            spacing(style, 3, 6)

    title = style_named(doc, "Title")
    set_font(title, size=22, bold=True, color=GREEN)
    spacing(title, 0, 6)
    subtitle = style_named(doc, "Subtitle")
    if subtitle is not None:
        set_font(subtitle, size=13, color=DARK, italic=False)
        spacing(subtitle, 0, 12)
    for name in ("Author", "Date", "Abstract"):
        style = style_named(doc, name)
        if style is not None:
            set_font(style, size=10, color=GREY)

    for level, size, before, after in ((1, 15, 18, 6), (2, 12.5, 14, 4), (3, 11, 10, 3), (4, 10.5, 8, 2)):
        style = style_named(doc, f"Heading {level}")
        set_font(style, size=size, bold=True, color=GREEN if level <= 2 else DARK)
        spacing(style, before, after, keep_next=True)

    for name in ("Caption", "Image Caption", "Table Caption"):
        style = style_named(doc, name)
        if style is not None:
            set_font(style, size=8.5, italic=True, color=GREY)
    for name in ("Source Code", "Verbatim Char"):
        style = style_named(doc, name)
        if style is not None:
            style.font.size = Pt(8.5)
    table_style(doc)
    for name in ("Header", "Footer"):   # the page-number fields take the paragraph's size, so set it on the style
        style = style_named(doc, name)
        if style is not None:
            set_font(style, size=8, color=GREY)

    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(section, side, Cm(2.0))
    section.top_margin, section.bottom_margin = Cm(2.2), Cm(2.0)
    section.header_distance, section.footer_distance = Cm(1.0), Cm(1.0)

    header = section.header.paragraphs[0]
    header.text = ""
    run = header.add_run(f"{PROJECT}  |  DSGF compliance pack")
    run.font.size, run.font.color.rgb, run.font.name = Pt(8), GREY, FONT
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    footer = section.footer.paragraphs[0]
    footer.text = ""
    left = footer.add_run(f"{ENGAGEMENT}  |  BeeSoft (Contractor)    Page ")
    left.font.size, left.font.color.rgb, left.font.name = Pt(8), GREY, FONT
    field(footer, "PAGE")
    of = footer.add_run(" of ")
    of.font.size, of.font.color.rgb, of.font.name = Pt(8), GREY, FONT
    field(footer, "NUMPAGES")
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.save(target)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
