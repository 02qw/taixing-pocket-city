"""Build the Chinese product brief Word document (docx) with stills and GIFs."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "docs" / "assets" / "media"
STILL = MEDIA / "still"
OUT = ROOT / "泰兴·掌心小城_产品说明文档.docx"

FONT = "Microsoft YaHei"
INK = RGBColor(0x20, 0x1D, 0x18)
MUTED = RGBColor(0x76, 0x6A, 0x59)
GOLD = RGBColor(0xA5, 0x79, 0x3D)
PALE_GOLD = "B58B4D"
CREAM = "FAF6EE"
PAPER = "FBF8F2"
LINE = "E4D8C4"
DARK = "24352D"
CONTENT_W = 16.6

# Filled after the first render (see the page numbers in the PDF preview).
TOC_PAGES = {"01": "3", "02": "4", "03": "6", "04": "7", "05": "9", "06": "11"}


def set_run(run, size=10, bold=None, color=None, font=FONT, italic=None):
    run.font.name = font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(key), font)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    return run


def style_font(style, size, bold=None, color=None, name=FONT):
    style.font.name = name
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(key), name)


def add_rich(parts, size=10, color=INK, after=5, before=0, line=1.45, align=None, keep=False, indent=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if align is not None:
        p.alignment = align
    if keep:
        pf.keep_with_next = True
    if indent is not None:
        pf.left_indent = Cm(indent)
    for part in parts:
        if isinstance(part, str):
            set_run(p.add_run(part), size=size, color=color)
        else:
            text, fmt = part
            set_run(
                p.add_run(text),
                size=fmt.get("size", size),
                bold=fmt.get("bold", False),
                color=fmt.get("color", color),
                italic=fmt.get("italic", None),
            )
    return p


def add_kicker(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    set_run(p.add_run(text), size=8.5, bold=True, color=GOLD)
    return p


def add_section_title(number, title, kicker):
    add_kicker(kicker)
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    set_run(p.add_run(f"{number}  "), size=22, bold=True, color=GOLD)
    set_run(p.add_run(title), size=22, bold=True, color=INK)
    # thin gold rule under the section heading
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "8")
    bottom.set(qn("w:color"), "D8C29B")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def add_subhead(text):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    set_run(p.add_run(text), size=13.5, bold=True, color=INK)
    return p


def add_bullet(parts, size=10, after=3):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.55)
    pf.first_line_indent = Cm(-0.42)
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.35
    set_run(p.add_run("●  "), size=7.5, color=GOLD)
    for part in parts:
        if isinstance(part, str):
            set_run(p.add_run(part), size=size, color=INK)
        else:
            text, fmt = part
            set_run(p.add_run(text), size=fmt.get("size", size), bold=fmt.get("bold", False), color=fmt.get("color", INK))
    return p


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")


def set_cell_margins(cell, top=70, bottom=70, left=95, right=95):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = tc_pr.find(qn("w:tcMar"))
    if mar is None:
        mar = OxmlElement("w:tcMar")
        tc_pr.append(mar)
    for side, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=LINE, size=4, inside_v=False, top=True, bottom=True, inside_h=True):
    tbl_pr = table._tbl.tblPr
    old = tbl_pr.find(qn("w:tblBorders"))
    if old is not None:
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    edges = {
        "top": top, "left": True, "bottom": bottom, "right": True,
        "insideH": inside_h, "insideV": inside_v,
    }
    for edge, shown in edges.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single" if shown else "nil")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def fix_table_widths(table, widths_cm):
    """Make Word/LibreOffice honour the requested column widths."""
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    for tag in ("w:tblLayout", "w:tblW"):
        old = tbl_pr.find(qn(tag))
        if old is not None:
            tbl_pr.remove(old)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    width = OxmlElement("w:tblW")
    width.set(qn("w:type"), "dxa")
    width.set(qn("w:w"), str(int(sum(widths_cm) * 567)))
    tbl_pr.append(width)
    for j, w in enumerate(widths_cm):
        table.columns[j].width = Cm(w)
    for row in table.rows:
        for j, w in enumerate(widths_cm):
            if j < len(row.cells):
                row.cells[j].width = Cm(w)


def add_hyperlink(paragraph, url, text, color=PALE_GOLD, size=9):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia"):
        rfonts.set(qn(key), FONT)
    rpr.append(rfonts)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color)
    rpr.append(c)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rpr.append(sz)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(u)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)
    return hyperlink


def write_cell(cell, text, size=8.8, bold=False, color=INK, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(cell)
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break()
        set_run(p.add_run(line), size=size, bold=bold, color=color)


def add_table(headers, rows, widths, header_fill=DARK, header_color=RGBColor(255, 255, 255),
              first_col_bold=True, font_size=8.8, header_size=8.6, row_fill=PAPER, align=None):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_table_widths(table, widths)
    set_table_borders(table, inside_v=False)
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.width = Cm(widths[j])
        set_cell_shading(cell, header_fill)
        write_cell(cell, h, size=header_size, bold=True, color=header_color, align=WD_ALIGN_PARAGRAPH.LEFT)
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))
    tr_pr.append(OxmlElement("w:cantSplit"))
    for i, row in enumerate(rows, 1):
        tr = table.rows[i]
        tr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j, value in enumerate(row):
            cell = tr.cells[j]
            cell.width = Cm(widths[j])
            if i % 2 == 0:
                set_cell_shading(cell, row_fill)
            write_cell(
                cell, value, size=font_size,
                bold=(first_col_bold and j == 0),
                color=INK if not (first_col_bold and j == 0) else INK,
                align=align if align else WD_ALIGN_PARAGRAPH.LEFT,
            )
    return table


def add_borderless_table(rows, cols, widths):
    table = doc.add_table(rows=rows, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_table_widths(table, widths)
    set_table_borders(table, top=False, bottom=False, inside_h=False, inside_v=False)
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        for j, cell in enumerate(row.cells):
            cell.width = Cm(widths[j])
            set_cell_margins(cell, top=30, bottom=30, left=60, right=60)
    return table


def add_stats(items):
    table = doc.add_table(rows=1, cols=len(items))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_table_widths(table, [CONTENT_W / len(items)] * len(items))
    set_table_borders(table, color="DFD2BC", inside_v=True, top=True, bottom=True, inside_h=False)
    for i, (number, label) in enumerate(items):
        cell = table.rows[0].cells[i]
        cell.width = Cm(CONTENT_W / len(items))
        set_cell_shading(cell, "F4ECDD")
        set_cell_margins(cell, top=100, bottom=100, left=90, right=70)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        set_run(p.add_run(number), size=20, bold=True, color=GOLD)
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(0)
        p2.paragraph_format.line_spacing = 1.15
        set_run(p2.add_run(label), size=8.2, color=MUTED)
    return table


def add_callout(label, text, fill="F3EAD9", accent="B68B4D"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    fix_table_widths(table, [CONTENT_W])
    set_table_borders(table, color="E0D2B8", size=4, inside_v=False, top=False, bottom=False, inside_h=False)
    cell = table.rows[0].cells[0]
    cell.width = Cm(CONTENT_W)
    set_cell_shading(cell, fill)
    set_cell_margins(cell, top=150, bottom=150, left=220, right=220)
    # left accent rule
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "28")
    left.set(qn("w:space"), "0")
    left.set(qn("w:color"), accent)
    borders.append(left)
    tc_pr.append(borders)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.4
    set_run(p.add_run(label + "　"), size=9.5, bold=True, color=GOLD)
    set_run(p.add_run(text), size=9.5, color=INK)
    return table


def add_caption(text, size=8.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.2
    set_run(p.add_run(text), size=size, color=MUTED)
    return p


def add_image(path, width_cm, caption=None, alt=""):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    shape = run.add_picture(str(path), width=Cm(width_cm))
    if alt:
        shape._inline.docPr.set("descr", alt)
        shape._inline.docPr.set("title", alt)
    if caption:
        add_caption(caption)
    return p


def add_image_grid(items, widths):
    """items: list of (path, width_cm, caption, alt)."""
    cols = len(widths)
    rows = (len(items) + cols - 1) // cols
    table = add_borderless_table(rows, cols, widths)
    for idx, (path, width_cm, cap, alt) in enumerate(items):
        row = table.rows[idx // cols]
        cell = row.cells[idx % cols]
        cell.width = Cm(widths[idx % cols])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(1)
        shape = p.add_run().add_picture(str(path), width=Cm(width_cm))
        if alt:
            shape._inline.docPr.set("descr", alt)
        cp = cell.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_before = Pt(2)
        cp.paragraph_format.space_after = Pt(2)
        cp.paragraph_format.line_spacing = 1.15
        set_run(cp.add_run(cap), size=8, color=MUTED)
    return table


def add_field(paragraph, field_name, size=8):
    run_begin = paragraph.add_run()
    set_run(run_begin, size=size, color=MUTED)
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_char)
    run_instr = paragraph.add_run()
    set_run(run_instr, size=size, color=MUTED)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_name} "
    run_instr._r.append(instr)
    run_sep = paragraph.add_run()
    set_run(run_sep, size=size, color=MUTED)
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_char2)
    set_run(paragraph.add_run("1"), size=size, color=MUTED)
    run_end = paragraph.add_run()
    set_run(run_end, size=size, color=MUTED)
    fld_char3 = OxmlElement("w:fldChar")
    fld_char3.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_char3)


def para_spacer(points=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(points)
    p.paragraph_format.line_spacing = 1
    set_run(p.add_run(""), size=2)


doc = Document()
doc.core_properties.title = "泰兴·掌心小城 产品说明文档"
doc.core_properties.subject = "产品是什么 / 消费人群 / 怎样交互 / 哪个 AI 生成 / 静态图片 / 动态图片"
doc.core_properties.author = "泰兴 · 掌心小城项目组"
doc.core_properties.keywords = "泰兴, 家乡文创, WebGPU, Blender, Seedream, 产品说明"

section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.05)
section.bottom_margin = Cm(1.85)
section.left_margin = Cm(2.2)
section.right_margin = Cm(2.2)
section.header_distance = Cm(0.95)
section.footer_distance = Cm(0.85)
section.different_first_page_header_footer = True

# Base typography
style_font(doc.styles["Normal"], 10, color=INK)
doc.styles["Normal"].paragraph_format.space_after = Pt(5)
doc.styles["Normal"].paragraph_format.line_spacing = 1.45
style_font(doc.styles["Heading 1"], 22, bold=True, color=INK)
style_font(doc.styles["Heading 2"], 13.5, bold=True, color=INK)

# Header / footer (not on the cover)
header = section.header
hp = header.paragraphs[0]
hp.text = ""
hp.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_W), WD_TAB_ALIGNMENT.RIGHT)
hp.paragraph_format.space_after = Pt(2)
set_run(hp.add_run("泰兴 · 掌心小城　｜　产品说明文档"), size=8, color=MUTED)
set_run(hp.add_run("\tPRODUCT BRIEF · 2026.12"), size=8, color=MUTED)
pPr = hp._p.get_or_add_pPr()
pBdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "6")
bottom.set(qn("w:space"), "6")
bottom.set(qn("w:color"), "DCCFB9")
pBdr.append(bottom)
pPr.append(pBdr)

footer = section.footer
fp = footer.paragraphs[0]
fp.text = ""
fp.paragraph_format.tab_stops.add_tab_stop(Cm(CONTENT_W), WD_TAB_ALIGNMENT.RIGHT)
fp.paragraph_format.space_before = Pt(2)
set_run(fp.add_run("github.com/02qw/taixing-pocket-city"), size=8, color=MUTED)
set_run(fp.add_run("\t第 "), size=8, color=MUTED)
add_field(fp, "PAGE")
set_run(fp.add_run(" 页 / 共 "), size=8, color=MUTED)
add_field(fp, "NUMPAGES")
set_run(fp.add_run(" 页"), size=8, color=MUTED)

# Make sure the first page header/footer remain blank
for p in section.first_page_header.paragraphs:
    p.text = ""
for p in section.first_page_footer.paragraphs:
    p.text = ""

# =====================================================================
# COVER
# =====================================================================
add_kicker("PRODUCT BRIEF　／　产品说明文档")
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
p.paragraph_format.space_after = Pt(4)
set_run(p.add_run("泰兴 · 掌心小城"), size=38, bold=True, color=INK)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(4)
set_run(p.add_run("一座可以走进去的家乡文创"), size=19, bold=False, color=GOLD)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(13)
p.paragraph_format.line_spacing = 1.35
set_run(
    p.add_run("等距 3D 微缩城市 · 七处街区 · 七套 Blender / WebGPU 内景 · 一张可以寄出的明信片"),
    size=9.5, color=MUTED,
)
add_image(STILL / "01-overview.jpg", 16.4,
          alt="泰兴·掌心小城主界面：等距3D微缩城市与七处街区",
          caption="主城全景：七处街区围绕中央银杏广场，南侧是长江、斜拉桥、灯塔与渡船")

meta_table = doc.add_table(rows=3, cols=4)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
fix_table_widths(meta_table, [3.0, 5.3, 3.0, 5.3])
set_table_borders(meta_table, color="E5D9C5", inside_v=True, top=True, bottom=True, inside_h=True)
meta = [
    ("作品形态", "单文件离线 HTML（约 27 MB）", "主题地区", "江苏 · 泰兴"),
    ("内景", "七处街区均可进入", "使用方式", "双击打开 · 无需联网"),
    ("静态图像", "Doubao-Seedream 5.5 · 19 张定稿", "版本日期", "2026 年 12 月 · v1.0"),
]
for i, row in enumerate(meta):
    for j, val in enumerate(row):
        cell = meta_table.rows[i].cells[j]
        cell.width = Cm([3.0, 5.3, 3.0, 5.3][j])
        set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
        if j % 2 == 0:
            set_cell_shading(cell, "F3EBDD")
        write_cell(cell, val, size=9 if j % 2 == 0 else 8.6, bold=(j % 2 == 0), color=MUTED if j % 2 == 0 else INK)

sp = doc.add_paragraph()
sp.paragraph_format.space_before = Pt(8)
sp.paragraph_format.space_after = Pt(0)
set_run(sp.add_run("阅读对象：课程评审 / 文旅与品牌合作方 / 设计与数字媒体同行　·　仓库："), size=8.2, color=MUTED)
add_hyperlink(sp, "https://github.com/02qw/taixing-pocket-city", "github.com/02qw/taixing-pocket-city", size=8.2)
sp2 = doc.add_paragraph()
sp2.paragraph_format.space_before = Pt(0)
sp2.paragraph_format.space_after = Pt(0)
set_run(sp2.add_run("本文件中的截图与 GIF 均来自当前版本的真实运行；AI 生成物与实机画面的来源在各章节单独标注。"), size=8.2, color=MUTED)
doc.add_page_break()

# =====================================================================
# CONTENTS
# =====================================================================
add_kicker("CONTENTS　／　目录")
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
p.paragraph_format.space_after = Pt(12)
set_run(p.add_run("这份文档回答六个问题"), size=22, bold=True, color=INK)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(12)
p.paragraph_format.line_spacing = 1.45
set_run(p.add_run("产品是什么、给谁用、怎么交互、由哪些 AI 生成、静态图片与动态图片分别是什么。"), size=10.5, color=MUTED)

toc_rows = [
    ("01", "产品是什么", "定位、形态、核心体验与产品层级", TOC_PAGES["01"]),
    ("02", "消费人群", "主要人群、典型人物与使用场景", TOC_PAGES["02"]),
    ("03", "怎么交互", "两次点击进入、热点动作、工序与全局操作", TOC_PAGES["03"]),
    ("04", "哪个 AI 生成的", "DeepSeek、Seedream 5.5、Blender MCP 与真实分工", TOC_PAGES["04"]),
    ("05", "静态图片", "AI 参考板、实机截图与七处内景总览", TOC_PAGES["05"]),
    ("06", "动态图片", "两段真实页面录制的 GIF 与查看方式", TOC_PAGES["06"]),
]
toc_table = doc.add_table(rows=len(toc_rows), cols=3)
toc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
fix_table_widths(toc_table, [1.15, 13.15, 2.3])
set_table_borders(toc_table, color="E5D9C5", inside_v=False, top=False, bottom=False, inside_h=True)
for i, (num, title, desc, page) in enumerate(toc_rows):
    row = toc_table.rows[i]
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    cells = row.cells
    for j, width in enumerate([1.15, 13.15, 2.3]):
        cells[j].width = Cm(width)
        cells[j].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cells[j], top=72, bottom=72, left=80, right=80)
    p0 = cells[0].paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.line_spacing = 1.05
    set_run(p0.add_run(num), size=13.5, bold=True, color=GOLD)
    p1 = cells[1].paragraphs[0]
    p1.paragraph_format.space_after = Pt(1)
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.line_spacing = 1.1
    set_run(p1.add_run(title), size=11.8, bold=True, color=INK)
    p1b = cells[1].add_paragraph()
    p1b.paragraph_format.space_before = Pt(0)
    p1b.paragraph_format.space_after = Pt(0)
    p1b.paragraph_format.line_spacing = 1.1
    set_run(p1b.add_run(desc), size=8.4, color=MUTED)
    p2 = cells[2].paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.line_spacing = 1.05
    set_run(p2.add_run("P." + page), size=9.5, color=GOLD)

add_callout("阅读提示", "先看 01 与 03 了解产品是什么、怎么玩；再看 04 了解 AI 的分工；05 与 06 是可直接用于汇报、展示或评审的静态与动态素材。")
add_subhead("文档中的图像来源标记")
add_bullet([("AI 生成静态图：", {"bold": True}), "Doubao-Seedream 5.5 生成的街区插画、角色与 7 张内景生产参考板，用于造型与视觉叙事。"])
add_bullet([("真实产品截图：", {"bold": True}), "用 Playwright 打开本地单文件页面截取的最终界面，不是后期合成图。"])
add_bullet([("动态 GIF：", {"bold": True}), "从真实页面用 Chromium DevTools screencast 录制的连续帧生成，不是 AI 视频模型生成。"])
doc.add_page_break()

# =====================================================================
# 01 PRODUCT
# =====================================================================
add_section_title("01", "产品是什么", "PRODUCT DEFINITION　／　产品定义")
add_rich([
    ("《泰兴 · 掌心小城》是一件以江苏泰兴为主题的互动电子文创。", {"bold": True}),
    "它把家乡收进一个可在浏览器中打开、转动、走进、聆听与寄出的 3D 微缩城市：七处街区围绕中央银杏广场，南侧是长江、斜拉桥、灯塔与渡船；每处街区都有独立的地方叙事、AI 插画与一套可以进入的 Blender 内景。",
], size=10.2, after=8)
add_callout("一句话定位", "把一座城收进掌心，再把掌心交给一次点击——一座能打开、能走进、能聆听、能寄出的 3D 家乡文创。")
add_rich([
    "它不是旅游宣传页，也不是开放世界游戏。它用一张张经过挑选的街区切片，把泰兴的地理、历史、非遗、风物与日常压缩成一段可探索、可核实、可带走的体验。所有街区都有事实来源；所有内景都由真实几何体、灯光和交互构成，而不是贴图或视频。",
], size=10, after=8)
add_stats([
    ("7", "处街区：银杏里、黄桥镇、琴韵坊、江岸、文脉巷、烟火集、根思里"),
    ("7", "套可进入内景：Blender 5.2 建模，WebGPU / TSL 渲染"),
    ("19", "张 Seedream 5.5 定稿图 + 8 个 Blender GLB"),
    ("203", "项自动走查通过（72 基线 + 28 琴韵坊 + 103 全街区）"),
])
para_spacer(4)
add_subhead("产品形态与核心体验")
add_bullet([("一个 HTML 文件：", {"bold": True}), "约 27 MB，双击即可离线打开；GLB、图像、字体、着色器与脚本全部内联，不需要服务器或安装依赖。"])
add_bullet([("一座等距城市：", {"bold": True}), "7 处街区围绕中央银杏广场；城市 GLB 约 208,128 个三角面，南侧有长江、斜拉桥、灯塔与渡船。"])
add_bullet([("七个可进入内景：", {"bold": True}), "每处街区都有独立场景与当地特色产物；七套内景合计 461,036 个三角面，支持 3D 热点与动作。"] )
add_bullet([("一组可追溯的故事：", {"bold": True}), "每处街区有数字、风物、看点与事实来源；底稿共 13 项参考来源。"])
add_bullet([("一套轻量传播工具：", {"bold": True}), "日 / 暮主题、合成环境声、创作手记、本地明信片生成；明信片与文案不上传。"] )
add_rich([
    ("产品边界：", {"bold": True}),
    "它不是实时图像生成器，也不是完整的旅游服务平台。Seedream 只在制作阶段生成参考板；用户打开产品时，加载页只加载本地参考图、GLB 与着色器。"
], size=10, before=5, after=6)
add_subhead("产品由哪五层组成")
add_table(
    ["层级", "包含什么", "用户感知"],
    [
        ["内容层", "7 处街区的地方叙事、数字、风物与 13 项来源；每处一个“当地特色产物”作为记忆锚点", "每处都有可以读、可以核对、可以转述的故事"],
        ["3D 层", "城市 GLB + 7 套内景 GLB；Blender 5.2 经本地 Blender MCP 脚本导出", "可旋转、可进入、有真实光影与空间关系"],
        ["图像层", "Seedream 5.5 的 7 张街区插画、2 张角色图、3 张建模参考、7 张内景生产参考板", "统一的编辑感与地方物产识别"],
        ["交互层", "两次点击进入、3 个热点、四道工序、动作效果、声音、明信片", "从“看”升级为“动手”，从城市进入街区生活"],
        ["技术层", "单文件 HTML、WebGL 2 / WebGPU、TSL、自写 GLSL、Web Audio、Canvas", "双击打开；现代桌面与手机浏览器可用"],
    ],
    [2.3, 8.3, 6.0],
    font_size=8.6,
)

# =====================================================================
# 02 AUDIENCE
# =====================================================================
add_section_title("02", "消费人群", "AUDIENCE　／　谁会用，为什么用")
add_rich([
    "《泰兴 · 掌心小城》的目标使用者不是一个泛化的“所有网民”，而是由强到弱的三个圈层：",
    ("与泰兴有情感连接的人", {"bold": True}), "、",
    ("需要地方文化内容的教育与文旅机构", {"bold": True}), "，以及",
    ("被视觉与故事吸引的泛文化用户", {"bold": True}), "。以下画像为产品定位设定，不是经过问卷统计的市场数据；它用于判断界面、语气与功能取舍。",
], size=10.2, after=8)
add_table(
    ["圈层", "人群", "画像", "核心诉求", "典型场景"],
    [
        ["核心", "泰兴籍在外青年与学生", "16–30 岁，在南京、上海、苏州等地读书或工作；习惯手机与社交媒体", "把家乡介绍给同学 / 朋友；在外地时看一眼熟悉的风物；转发一张有面子的地方名片", "宿舍、通勤、节日前后的朋友圈与聊天窗口"],
        ["核心", "本地中小学生与教师", "12–18 岁；班主任、语文 / 历史 / 美术 / 信息科技教师", "用可看的 3D 场景理解家乡银杏、黄桥烧饼、非遗与大桥；课堂上有可直接演示的素材", "乡土课程、项目式学习、主题班会、研学"],
        ["扩展", "到访泰兴的游客与文化爱好者", "20–45 岁；周末短途、自驾或路过", "在几分钟内获得“这座城市有什么”的完整印象；离城时带走一张可保存的明信片", "高铁上、酒店、景点休息区、朋友转发"],
        ["合作", "文旅运营、展陈与品牌方", "泰兴本地文旅机构、非遗馆、文博场馆、文创商店", "低门槛的展陈 / 活动大屏素材；可定制街区；不依赖后端与网络", "展厅大屏、研学活动、城市推介会、文创快闪"],
        ["同行", "设计与 AI 共创课程同行", "设计、数字媒体、交互、人工智能相关学生与教师", "看一个 AI 共创项目如何分工、如何验收；参考提示词、脚本与测试", "课程评审、作品集、工作坊、项目复盘"],
    ],
    [1.5, 3.1, 4.3, 4.4, 3.3],
    font_size=8.2,
    first_col_bold=True,
)
para_spacer(5)
add_subhead("三个人物：把“受众”变成场景")
personas = doc.add_table(rows=1, cols=3)
personas.alignment = WD_TABLE_ALIGNMENT.CENTER
fix_table_widths(personas, [5.5, 5.5, 5.5])
set_table_borders(personas, color="E1D4BE", inside_v=True, top=True, bottom=True, inside_h=True)
persona_data = [
    ("陈同学 · 19 岁", "在南京读大一的泰兴人", "想让室友知道“泰兴不只是银杏”。在宿舍打开 HTML，点开琴韵坊，试听一段提琴，生成一张明信片发到群里。", "共情 + 分享"),
    ("李老师 · 35 岁", "本地小学语文 / 乡土课教师", "课上用银杏里讲古树与节气，用黄桥镇讲烧饼与古镇；用 3D 场景代替平面图片，把“本地”讲具体。", "知识 + 课堂"),
    ("周小姐 · 28 岁", "周末到泰兴的短途游客", "没有时间做攻略。打开网页，在十分钟内看到七处街区、三个心动的地方，并带走一张“把泰兴寄给朋友”的明信片。", "发现 + 留存"),
]
for i, (name, role, story, tag) in enumerate(persona_data):
    cell = personas.rows[0].cells[i]
    cell.width = Cm(5.5)
    set_cell_margins(cell, top=140, bottom=140, left=150, right=150)
    set_cell_shading(cell, "F5EDDF")
    p1 = cell.paragraphs[0]
    p1.paragraph_format.space_after = Pt(2)
    set_run(p1.add_run(name), size=11, bold=True, color=GOLD)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(5)
    set_run(p2.add_run(role), size=8.2, color=MUTED)
    p3 = cell.add_paragraph()
    p3.paragraph_format.space_after = Pt(4)
    p3.paragraph_format.line_spacing = 1.35
    set_run(p3.add_run(story), size=8.5, color=INK)
    p4 = cell.add_paragraph()
    p4.paragraph_format.space_before = Pt(0)
    p4.paragraph_format.space_after = Pt(0)
    set_run(p4.add_run(tag), size=8, bold=True, color=GOLD)
para_spacer(6)
add_subhead("从使用动机到设计回应")
add_table(
    ["他们的问题", "产品给出的回答"],
    [
        ["“不想下载 App，也不想注册账号。”", "一个约 27 MB 的 HTML 文件，双击离线打开；无登录、无网络依赖。"],
        ["“我想看最值得看的，不想自己翻攻略。”", "七处街区 + 七套内景，都是经过编辑取舍的切片；每处最多三个热点。"],
        ["“怎么知道这些数字不是瞎编的？”", "文案自带来源与年份；项目维护 13 项参考来源；用词与数字逐条校对。"],
        ["“我想带走一点东西。”", "一张 1080 × 1350 的本地明信片：可保存为 PNG，也可复制文案；不上传、不登录。"],
        ["“我想把它交给别人看。”", "单文件即可分发；创作手记面板与 PDF 手记可以解释“这是怎么做出来的”。"],
    ],
    [6.1, 10.5],
    font_size=9,
    first_col_bold=False,
)
add_rich([
    ("位置总结：", {"bold": True}),
    "它更像一张会动、会说话、能走进去的城市明信片，而不是一个需要长期运营的内容平台。对个人，它是一份可以分享的家乡名片；对机构，它是一块可离线运行的轻量展陈。"
], size=9.5, before=6, after=4)
doc.add_page_break()

# =====================================================================
# 03 INTERACTION
# =====================================================================
add_section_title("03", "怎么交互", "INTERACTION　／　从看到动手")
add_rich([
    "交互的第一原则是克制：先让人看清城市，再邀请他走进一条街；进入之后，每处只保留三个热点，让用户从“看”升级为“动手”。所有操作都同时支持桌面与手机，且保留返回与取消的出口。",
], size=10.2, after=6)
add_image(MEDIA / "interaction-flow.png", 16.4, "图 1｜从主城到内景的交互路径：第一次点击、第二次点击、加载页、内景与动手交互")
add_subhead("主城里的全局操作")
add_table(
    ["操作", "结果", "桌面", "手机"],
    [
        ["旋转城市", "绕中央视角转动，保持克制的角度范围", "按住拖动", "单指拖动"],
        ["缩放", "拉近或拉远", "滚轮", "双指捏合"],
        ["复位", "回到默认全景视角", "双击画面 / 点「全景」", "双击 / 点「全景」"],
        ["选择街区", "相机聚焦，右侧信息卡滑入，并出现「走进街区」", "点击街区、浮签或底部导航", "轻点街区或底部导航"],
        ["进入内景", "加载该街区的参考板、GLB 与着色器", "再次点击同一街区，或点「走进街区」", "同样；也可点信息卡里的按钮"],
        ["切换主题", "日光 ↔ 暮色；光照、窗灯、背景与 UI 过渡", "顶栏「暮色 / 日光」", "顶栏按钮"],
        ["开启声音", "合成环境声；再次点击关闭", "顶栏「声音」", "顶栏按钮"],
        ["全局面板", "创作手记：制作方法、对话与来源；明信片：生成 / 保存 / 复制", "顶栏与信息卡", "顶栏与底部抽屉"],
        ["返回", "逐个关闭面板、弹窗或内景", "Esc / 关闭按钮", "返回按钮 / 点击遮罩"],
    ],
    [2.2, 6.3, 4.1, 4.0],
    font_size=8.4,
    first_col_bold=True,
)
para_spacer(4)
add_subhead("七个街区怎么玩")
add_rich([
    "下列每个街区的第一个热点都是当地特色产物；点它或点底部对应按钮，会打开面板，并触发该街区的代表动作。带「工序」的热点还会在面板中出现四步按钮，点击可逐步切换。",
], size=9.3, after=4)
add_table(
    ["街区", "特色产物 / 点击后", "另外两个热点", "动作、声音与画面"],
    [
        ["银杏里", "银杏茶 · 白果 →「斟一盏银杏茶」", "一叶银杏茶（四道茶焙工序）；古银杏与浅池（摇一树金叶）", "白色茶烟粒子 + 柔和蒸汽声；四步切换；金色叶片粒子 + 风铃音"],
        ["黄桥镇", "黄桥烧饼 →「掰开一只烧饼」", "一炉芝麻香（四道工序）；黄桥古桥（点亮桥头灯）", "暖色碎屑粒子 + 轻击声；炉火暖光；灯笼光脉冲 + 风铃音"],
        ["琴韵坊", "黄桥提琴 →「拨动琴弦」", "一把琴的诞生（四道工序）；提琴湖（再投一颗石子）", "合成提琴四音句 + 暖光脉冲；木屑粒子；TSL 水面同心涟漪 + 水滴声"],
        ["江岸", "江沙蟹 →「掀开蟹笼」", "白色灯塔（旋转灯塔光束）；常泰长江大桥（点亮桥灯）", "蒸汽粒子与轻响；灯塔光脉冲 + 和弦音；桥灯火花 + 和弦音"],
        ["文脉巷", "泰兴杖头木偶 →「让木偶作个揖」", "一尊木偶的诞生（四道工序）；花鼓小戏台（敲一段花鼓）", "木鱼声 + 暖光脉冲；刻木 / 彩绘四步；鼓声 + 暖光粒子"],
        ["烟火集", "宣堡小馄饨 →「添一勺热汤」", "一张馄饨皮（四道工序）；早市长街（看一盏灯亮起）", "蒸汽粒子与汽声；擀皮 / 包馅四步；灯笼光脉冲 + 风铃音"],
        ["根思里", "根思新米 →「捧一捧新米」", "长明灯（添一盏灯油）；红绸步道（让红绸起舞）", "米粒沙响；灯焰光脉冲 + 低音铃；红色粒子 + 风铃音"],
    ],
    [1.35, 4.25, 5.3, 5.7],
    font_size=8.2,
    first_col_bold=True,
)
para_spacer(4)
add_subhead("进入内景之后")
add_bullet([("环视与缩放：", {"bold": True}), "在 3D 内景中拖动旋转、滚轮 / 双指缩放、双击复位；面板打开时镜头会主动让出右侧空间。"])
add_bullet([("三种打开热点的方式：", {"bold": True}), "点 3D 场景中的物件、点画面上的标记点，或点底部对应按钮。"])
add_bullet([("面板里的交互：", {"bold": True}), "有工序的热点显示 4 个步骤按钮；主按钮重复 / 推进该热点的动作；「继续逛逛」收起面板。"])
add_bullet([("两层退出：", {"bold": True}), "面板打开时第一次 Esc / 关闭收起面板，第二次退出内景回到已选中的街区。"])
add_bullet([("加载时也可以退出：", {"bold": True}), "加载页的「先不进去」会立即取消进入，回到城市界面。"])

# =====================================================================
# 04 AI
# =====================================================================
add_section_title("04", "哪个 AI 生成的", "AI CREDITS　／　谁生成了什么")
add_callout(
    "先给结论",
    "静态图像由豆包 Seedream 5.5 生成；网页、脚本、文案与说明文档由 DeepSeek 生成并迭代；Blender 5.2 负责建模，经本地 Blender MCP 执行脚本；本文件中的 GIF 是真实页面的录屏转码，不是 AI 视频生成。",
)
add_rich([
    "这个项目里“AI 生成”的含义并不相同：图像模型负责画参考图和艺术插画，编程 AI 负责写脚本与前端，Blender 是确定性的建模工具而不是生成式 3D 模型。把三者分开，才可解释为什么每一步都能被检查、迭代和复现。",
], size=10, before=7, after=7)
add_table(
    ["环节", "AI / 工具", "生成或产出", "人的工作"],
    [
        ["静态图像", "Doubao-Seedream-5.5\nModel ID：doubao-seedream-5-5-261028", "7 张街区插画（4:5 透明）、2 张角色图、3 张建模参考（1920×1280）、7 张内景生产参考板（1536×1024）；合计 19 张定稿，22 次生成调用", "给出约束提示词，筛选、核对、返工与验收；选择把哪一张放进产品"],
        ["3D 建模", "DeepSeek 编写 Python 建模脚本；Blender 5.2.0 LTS + 本地 Blender MCP（mcp-for-blender 2.6.7）", "城市 GLB（208,128 面）+ 七套内景 GLB（合计 461,036 面）；8 个 glTF 2.0 模型；7 套内景的布景、材质、命名与导出", "确定建模规格、检查参考板与构建结果、调整取景、热点与结构"],
        ["交互网页", "DeepSeek（AI 编程助手）与 Three.js / WebGPU / TSL / Web Audio / Canvas", "单文件 HTML（约 27 MB）、WebGL 2 主城、WebGPU / TSL 内景、交互状态与 7 个内景配置、自动走查脚本", "提问、定风格、定交互、排查问题、做版本选择与 203 项验收"],
        ["文案与文档", "DeepSeek + 人工校对", "七处街区叙事、提示词、README、19 页创作手记、对话记录与本产品说明；项目维护 13 项来源", "新闻事实与数字核对、逐年口径检查、语气与结构取舍"],
        ["动态 GIF", "不是 AI 视频模型：Playwright 驱动 Chromium，DevTools screencast 录制真实页面；Pillow 编码 GIF", "2 段动图：进入街区流程（约 7.2 秒）、琴韵坊内景交互（约 4.4 秒）", "设计演示脚本、录屏、剪取片段与节奏控制"],
    ],
    [1.45, 4.35, 7.1, 3.7],
    font_size=7.8,
    first_col_bold=True,
)
para_spacer(5)
add_subhead("生成物与关键数字")
add_stats([
    ("19", "张 Seedream 5.5 定稿图（7 街区 + 2 角色 + 3 建模参考 + 7 内景参考板）"),
    ("7", "张内景生产参考板，每张 1536×1024、6,144 output tokens（合计 43,008）"),
    ("8", "个 Blender GLB：城市 208,128 面 + 七套内景 461,036 面"),
    ("2", "段真实页面录制的 GIF；没有 AI 视频生成"),
])
para_spacer(4)
add_bullet([("Seedream 的用法：", {"bold": True}), "一街一板、每街区只生成一张 1536×1024 的生产参考板，不生成海报、不生成变体、不额外生成材质板；参考板底部自带六个材质球，兼任材质标定。"])
add_bullet([("七张新参考板的统计：", {"bold": True}), "六个新街区各 6,144 output tokens，合计 36,864；加上琴韵坊试点后，七个街区共 43,008 output tokens；输入参考图 0 张。"])
add_bullet([("密钥如何被使用：", {"bold": True}), "Seedream 的 API Key 只在本地制作阶段从环境变量读取；没有写入源码、图片元数据、文档或产品。用户运行时不会调用图像 API。"])

doc.add_page_break()

# =====================================================================
# 05 STATIC IMAGES
# =====================================================================
add_section_title("05", "静态图片", "STILL GALLERY　／　AI 图像与实机截图")
add_rich([
    "这一节区分两类静态图：一类是 AI 生成的参考与叙事图像；另一类是真实产品截图。前者服务于造型、配色与故事；后者证明最终交付的界面、交互与视觉状态。",
], size=10.2, after=6)
add_subhead("真实产品截图")
add_image_grid([
    (STILL / "02-qinyun.jpg", 7.9, "第一次点击：聚焦街区，右侧弹出信息卡，并出现「走进街区」", "第一次点击琴韵坊后的产品界面"),
    (STILL / "11-interior-loading.jpg", 7.9, "加载页：展示该街区的参考板、进度与阶段提示", "进入琴韵坊时的加载页面"),
    (STILL / "12-interior-hero.jpg", 7.9, "琴韵坊内景：Blender 几何 + WebGPU / TSL 渲染", "琴韵坊 WebGPU 内景"),
    (STILL / "05-postcard.jpg", 7.9, "在本地生成的明信片：可保存 1080 × 1350 PNG，也可复制文案", "琴韵坊明信片弹窗"),
], [8.3, 8.3])
add_caption("图 2–5｜四张静态截图均来自本地 index.html 的实际运行；没有后期拼贴或改动 UI 文字。")
add_image(MEDIA / "interiors-grid.jpg", 16.4, "图 6｜七处街区七套内景：银杏茶院、黄桥炉火、提琴工坊、江岸灯塔、木偶戏台、早市长街、松柏庭院")
add_image(MEDIA / "boards-grid.jpg", 16.4, "图 7｜七张 Seedream 5.5 生产参考板：一街一板，同一张图同时指导 Blender 建模与 WebGPU / TSL 着色")
doc.add_page_break()

# =====================================================================
# 06 DYNAMIC IMAGES
# =====================================================================
add_section_title("06", "动态图片", "MOTION GALLERY　／　真实页面录制的 GIF")
add_rich([
    "下面的两张 GIF 都来自真实产品运行：用 Chromium DevTools 的 screencast 在点击、加载与移动鼠标时连续取帧，再用 Pillow 合成。不是 AI 生成的视频，也不是手工逐帧绘制的动画。",
], size=10.2, after=5)
add_callout("在 Word 中查看动图", "GIF 会在支持动画的 Word / WPS 阅读视图中自动播放；如果当前界面只显示一格静态画面，直接打开 docs/assets/media/ 下的同名 GIF，或在浏览器中查看 GitHub 仓库中的文件。")
add_image(MEDIA / "01-enter-yinxing.gif", 14.6, "动图 01｜进入街区：主城全景 → 第一次点击银杏里 → 信息卡 → 点击「走进街区」→ 加载页 → 银杏里内景（约 7.2 秒，800×500，8 fps）")
add_bullet([("动图里的三个细节：", {"bold": True}), "① 第一次点击后，相机抬升并聚焦银杏里；② 加载页的标题、参考板和进度都对应银杏里；③ 进入后变为透视内景，可以继续拖动环视。"])
add_bullet([("为什么是 GIF：", {"bold": True}), "它保留点击、加载、相机运动和粒子的时间关系，比一组静态截图更接近真实体验；同时可在几乎任何文档与浏览器中播放。"])
add_image(MEDIA / "02-interior-qinyun.gif", 14.6, "动图 02｜内景交互：琴韵坊 → 打开提琴湖面板 → 投石触发 TSL 水波 → 切换到提琴 → 拨动琴弦（约 4.4 秒，800×500，8 fps）")
add_table(
    ["文件", "内容", "参数 / 来源"],
    [
        ["01-enter-yinxing.gif", "二次点击进入银杏里：主城 → 信息卡 → 加载页 → 内景", "800×500 · 8 fps · 约 7.2 秒；Chromium screencast 真实录屏"],
        ["02-interior-qinyun.gif", "琴韵坊内景的湖面面板、TSL 水波与提琴面板", "800×500 · 8 fps · 约 4.4 秒；Chromium screencast 真实录屏"],
    ],
    [3.3, 8.0, 5.3],
    font_size=8.4,
    first_col_bold=True,
)
para_spacer(6)
add_rich([
    ("如果想在汇报里只用静态帧：", {"bold": True}),
    "两张 GIF 的首帧 / 关键状态同时保存在 docs/assets/media/ 的 poster 文件中；正文 05 节的静态图也已经覆盖了信息卡、加载页、内景与明信片等关键界面。",
], size=9.3, after=5)
add_callout(
    "素材与复现",
    "GIF 生成脚本：scripts/capture_product_gifs.py；静态网格与流程图脚本：scripts/make_product_media.py；文档生成脚本：scripts/build_product_doc.py。项目仓库：github.com/02qw/taixing-pocket-city。",
)

doc.core_properties.comments = (
    "产品说明文档。来源：泰兴·掌心小城 v1.0；静态图像由 Doubao-Seedream-5.5 生成，"
    "网页与脚本由 DeepSeek 协助生成，3D 由 Blender 5.2 + MCP 建模；GIF 为真实页面录制。"
)

doc.save(OUT)
print("saved", OUT, f"{OUT.stat().st_size/1024/1024:.1f} MB")
