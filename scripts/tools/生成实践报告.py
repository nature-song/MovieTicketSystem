# -*- coding: utf-8 -*-
"""
生成《数据库系统实践》课程实践报告。

用法：
    python scripts/tools/生成实践报告.py                 # 第一遍：目录页码占位
    python scripts/tools/生成实践报告.py --use-map        # 读取 _build/page_map.json 后重生成

实现方式：以《系统设计报告（修订版）》为模板，保留封面、页眉和分节页码设置，
清空正文后按 Markdown 风格的源稿重新排版。
"""
import argparse
import copy
import io
import json
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "docs", "09-课程实践报告")
SRC_DIR = os.path.join(ROOT, "scripts", "tools", "报告源稿")
TEMPLATE = os.path.join(ROOT, "docs", "02-系统设计", "8208240230-宋子谦-系统设计报告（修订版）.docx")
OUT_DOCX = os.path.join(WORK, "8208240230-宋子谦-课程实践报告.docx")
BUILD_DIR = os.path.join(WORK, "_build")
PAGE_MAP = os.path.join(BUILD_DIR, "page_map.json")

HEADER_TEXT = "数据库系统实践 · 影院订票管理系统 · 课程实践报告"
CONTENT_WIDTH = 15.8  # cm
ACCENT_FILL = "E9EEF5"
CODE_FILL = "F5F5F5"
CODE_FONT = "Consolas"
EAST_FONT = "宋体"
WEST_FONT = "Times New Roman"

SOURCE_FILES = ["01-需求分析.md", "02-系统设计.md", "03-系统实现.md", "04-测试与总结.md"]


# ------------------------------------------------------------------ 源稿解析
def parse_content():
    blocks = []
    for fn in SOURCE_FILES:
        path = os.path.join(SRC_DIR, fn)
        lines = io.open(path, encoding="utf-8").read().splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            s = line.strip()
            if not s:
                i += 1
                continue
            if s.startswith("### "):
                blocks.append(("h3", s[4:].strip()))
                i += 1
            elif s.startswith("## "):
                blocks.append(("h2", s[3:].strip()))
                i += 1
            elif s.startswith("# "):
                blocks.append(("h1", s[2:].strip()))
                i += 1
            elif s.startswith("@T "):
                parts = s[3:].split("|")
                caption = parts[0].strip()
                widths = [float(x) for x in parts[1].split(",")] if len(parts) > 1 else None
                i += 1
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    row = lines[i].strip().strip("|")
                    rows.append([c.strip() for c in row.split("|")])
                    i += 1
                blocks.append(("table", {"caption": caption, "widths": widths, "rows": rows}))
            elif s.startswith("@F "):
                parts = s[3:].split("|")
                caption = parts[0].strip()
                path = parts[1].strip()
                width = float(parts[2].strip()) if len(parts) > 2 else 14.5
                blocks.append(("figure", {"caption": caption, "path": path, "width": width}))
                i += 1
            elif s.startswith("```"):
                i += 1
                code = []
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    code.append(lines[i])
                    i += 1
                i += 1
                blocks.append(("code", "\n".join(code)))
            elif s.startswith("- "):
                blocks.append(("bullet", s[2:].strip()))
                i += 1
            elif re.match(r"^\d+\.\s", s):
                blocks.append(("number", s))
                i += 1
            elif s.startswith("> "):
                blocks.append(("quote", s[2:].strip()))
                i += 1
            else:
                blocks.append(("p", s))
                i += 1
    return blocks


def collect_headings(blocks):
    out = []
    for kind, value in blocks:
        if kind == "h1":
            out.append((1, value))
        elif kind == "h2":
            out.append((2, value))
    return out


# ------------------------------------------------------------------ XML 小工具
def set_run_font(run, size=None, bold=None, east=EAST_FONT, west=WEST_FONT, color=None):
    run.font.name = west
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), west)
    rfonts.set(qn("w:hAnsi"), west)
    rfonts.set(qn("w:eastAsia"), east)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def shade_paragraph(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def mark_header_row(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    cantSplit = OxmlElement("w:cantSplit")
    cantSplit.set(qn("w:val"), "true")
    trPr.append(cantSplit)


def add_inline_runs(paragraph, text, size=10.5, bold=False, east=EAST_FONT, west=WEST_FONT):
    """支持 **加粗** 的简单内联解析"""
    pos = 0
    for m in re.finditer(r"\*\*(.+?)\*\*", text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos:m.start()])
            set_run_font(r, size=size, bold=bold, east=east, west=west)
        r = paragraph.add_run(m.group(1))
        set_run_font(r, size=size, bold=True, east=east, west=west)
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        set_run_font(r, size=size, bold=bold, east=east, west=west)


# ------------------------------------------------------------------ 正文渲染
class Builder:
    def __init__(self, page_map=None):
        self.doc = Document(TEMPLATE)
        self.page_map = page_map or {}
        self.headings = []
        self.h1_count = 0
        self._prepare_template()

    # ---------- 清空模板正文，保留封面与分节设置 ----------
    def _prepare_template(self):
        body = self.doc.element.body
        children = list(body)

        # 找到“目　　录”段落
        toc_idx = None
        for i, el in enumerate(children):
            if el.tag.endswith("}p") and "目" in "".join(el.itertext()) and "录" in "".join(el.itertext()):
                toc_idx = i
                break
        if toc_idx is None:
            raise RuntimeError("模板中未找到目录段落")

        cover_elems = [copy.deepcopy(el) for el in children[:toc_idx]]
        toc_heading = copy.deepcopy(children[toc_idx])

        # 找到目录节的 sectPr 段落（第一个在 toc_heading 之后且含 sectPr 的段落）
        toc_sect_para = None
        for el in children[toc_idx + 1:]:
            if el.tag.endswith("}p") and el.find(qn("w:pPr") + "/" + qn("w:sectPr")) is not None:
                toc_sect_para = copy.deepcopy(el)
                break
            if el.find(".//" + qn("w:sectPr")) is not None:
                toc_sect_para = copy.deepcopy(el)
                break
        if toc_sect_para is None:
            raise RuntimeError("模板中未找到目录分节符")

        final_sect = copy.deepcopy(children[-1]) if children[-1].tag.endswith("}sectPr") else None

        # 清空 body
        for el in list(body):
            body.remove(el)

        # 放回封面
        for el in cover_elems:
            body.append(el)
        # 修改封面文字
        for el in cover_elems:
            txt = "".join(el.itertext())
            if el.tag.endswith("}p") and "系 统 设 计 报 告" in txt and len(txt) < 80:
                self._replace_para_text(el, "课 程 实 践 报 告")
            elif el.tag.endswith("}p") and "（含系统架构设计与数据库设计）" in txt:
                self._replace_para_text(el, "（含需求分析、系统设计、系统实现、系统测试与实践总结）")
            elif el.tag.endswith("}tbl"):
                # 封面信息表：把“提交日期”一行改成本次提交日期（日期被拆成多个 run）
                for tr in el.iter(qn("w:tr")):
                    cells = tr.findall(qn("w:tc"))
                    if len(cells) >= 2 and "提交日期" in "".join(cells[0].itertext()):
                        paras = cells[1].findall(qn("w:p"))
                        if paras:
                            runs = paras[0].findall(qn("w:r"))
                            if runs:
                                ts = runs[0].findall(qn("w:t"))
                                if ts:
                                    ts[0].text = "2026年12月18日"
                                    for t in ts[1:]:
                                        t.text = ""
                                for r in runs[1:]:
                                    paras[0].remove(r)
                            for p2 in paras[1:]:
                                cells[1].remove(p2)

        # 目录标题
        body.append(toc_heading)

        # 目录条目占位：先记下 toc_sect_para，稍后插入
        self._body = body
        self._toc_sect_para = toc_sect_para
        self._final_sect = final_sect

        # 页眉文字
        try:
            hp = self.doc.sections[0].header.paragraphs[0]
            if hp.runs:
                hp.runs[0].text = HEADER_TEXT
                for r in hp.runs[1:]:
                    r.text = ""
            else:
                hp.add_run(HEADER_TEXT)
        except Exception as e:
            print("页眉修改失败:", e)

    @staticmethod
    def _replace_para_text(p_el, text):
        """保留段落及首个 run 的格式，替换文字"""
        runs = p_el.findall(qn("w:r"))
        if not runs:
            return
        first = runs[0]
        for t in first.findall(qn("w:t")):
            first.remove(t)
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        first.append(t)
        for r in runs[1:]:
            p_el.remove(r)

    # ---------- 目录 ----------
    def add_toc(self, headings):
        # 目录条目：缓存页码 + TOC 域（在 Word 中右键“更新域”可按实际排版重算页码）
        paras = []
        for level, text in headings:
            p = self.doc.add_paragraph(style="toc 1" if level == 1 else "toc 2")
            paras.append(p)
            pPr = p._p.get_or_add_pPr()
            tabs = OxmlElement("w:tabs")
            tab = OxmlElement("w:tab")
            tab.set(qn("w:val"), "right")
            tab.set(qn("w:leader"), "dot")
            tab.set(qn("w:pos"), "8958")
            tabs.append(tab)
            pPr.append(tabs)
            r = p.add_run(text)
            set_run_font(r, size=10.5, bold=(level == 1))
            p.add_run("\t")
            page = self.page_map.get(text, "00")
            r2 = p.add_run(str(page))
            set_run_font(r2, size=10.5, bold=(level == 1))

        if paras:
            def fld_run(kind=None, instr=None):
                r = OxmlElement("w:r")
                if kind:
                    fc = OxmlElement("w:fldChar")
                    fc.set(qn("w:fldCharType"), kind)
                    r.append(fc)
                if instr is not None:
                    it = OxmlElement("w:instrText")
                    it.set(qn("xml:space"), "preserve")
                    it.text = instr
                    r.append(it)
                return r

            first = paras[0]._p
            pPr = first.find(qn("w:pPr"))
            pos = (list(first).index(pPr) + 1) if pPr is not None else 0
            for off, el in enumerate([fld_run(kind="begin"),
                                      fld_run(instr=' TOC \\o "1-2" \\h \\z \\u '),
                                      fld_run(kind="separate")]):
                first.insert(pos + off, el)
            paras[-1]._p.append(fld_run(kind="end"))

    # ---------- 标题 ----------
    def add_heading(self, level, text):
        style = {1: "Heading 1", 2: "Heading 2", 3: "Heading 3"}[level]
        p = self.doc.add_paragraph(style=style)
        if level == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if self.h1_count > 0:
                p.paragraph_format.page_break_before = True
            self.h1_count += 1
        r = p.add_run(text)
        # 标题统一使用黑体（与封面一致），字号沿用样式
        rpr = r._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        rfonts.set(qn("w:ascii"), "黑体")
        rfonts.set(qn("w:hAnsi"), "黑体")
        rfonts.set(qn("w:eastAsia"), "黑体")
        return p

    # ---------- 段落 ----------
    def add_paragraph(self, text):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_inline_runs(p, text)
        return p

    def add_bullet(self, text):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.74)
        p.paragraph_format.first_line_indent = Cm(-0.37)
        add_inline_runs(p, "•  " + text)
        return p

    def add_number(self, text):
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.74)
        add_inline_runs(p, text)
        return p

    def add_quote(self, text):
        p = self.doc.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Cm(0.74)
        r = p.add_run(text)
        set_run_font(r, size=9.5, color=RGBColor(0x55, 0x55, 0x55))
        return p

    # ---------- 代码块 ----------
    def add_code(self, code):
        p = self.doc.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Cm(0.3)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        shade_paragraph(p, CODE_FILL)
        lines = code.split("\n")
        for idx, line in enumerate(lines):
            r = p.add_run(line)
            set_run_font(r, size=8.5, east=EAST_FONT, west=CODE_FONT)
            if idx < len(lines) - 1:
                r.add_break()
        return p

    # ---------- 图片 ----------
    def add_figure(self, caption, rel_path, width_cm):
        abs_path = os.path.join(WORK, rel_path)
        if not os.path.exists(abs_path):
            raise RuntimeError("图片不存在: " + abs_path)
        p = self.doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(abs_path, width=Cm(width_cm))

        cap = self.doc.add_paragraph(style="Normal")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(8)
        r = cap.add_run(caption)
        set_run_font(r, size=9, bold=True)

    # ---------- 表格 ----------
    def add_table(self, caption, widths, rows):
        cap = self.doc.add_paragraph(style="Normal")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(6)
        cap.paragraph_format.space_after = Pt(3)
        cap.paragraph_format.keep_with_next = True
        r = cap.add_run(caption)
        set_run_font(r, size=9, bold=True)

        ncols = len(rows[0])
        if widths is None or len(widths) != ncols:
            widths = [CONTENT_WIDTH / ncols] * ncols
        # 按目标总宽缩放
        target = 15.6
        total = sum(widths)
        if total > 0:
            widths = [w * target / total for w in widths]

        table = self.doc.add_table(rows=len(rows), cols=ncols)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        for ci, w in enumerate(widths):
            table.columns[ci].width = Cm(w)

        for ri, row in enumerate(rows):
            for ci in range(ncols):
                cell = table.cell(ri, ci)
                cell.width = Cm(widths[ci])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                text = row[ci] if ci < len(row) else ""
                p = cell.paragraphs[0]
                p.style = self.doc.styles["Normal"]
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(1.5)
                p.paragraph_format.line_spacing = 1.15
                if ri == 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    shade_cell(cell, ACCENT_FILL)
                    r = p.add_run(text)
                    set_run_font(r, size=8.5, bold=True)
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    r = p.add_run(text)
                    set_run_font(r, size=8.5)
            if ri == 0:
                mark_header_row(table.rows[0])

        # 表后留一点空隙
        sp = self.doc.add_paragraph(style="Normal")
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(0)
        sp.paragraph_format.line_spacing = 1.0
        r = sp.add_run("")
        set_run_font(r, size=4)
        return table

    # ---------- 组装 ----------
    def build(self, blocks):
        headings = collect_headings(blocks)
        self.add_toc(headings)
        # 目录节结束段落
        self._body.append(self._toc_sect_para)

        for kind, value in blocks:
            if kind == "h1":
                self.add_heading(1, value)
            elif kind == "h2":
                self.add_heading(2, value)
            elif kind == "h3":
                self.add_heading(3, value)
            elif kind == "p":
                self.add_paragraph(value)
            elif kind == "bullet":
                self.add_bullet(value)
            elif kind == "number":
                self.add_number(value)
            elif kind == "quote":
                self.add_quote(value)
            elif kind == "code":
                self.add_code(value)
            elif kind == "figure":
                self.add_figure(value["caption"], value["path"], value["width"])
            elif kind == "table":
                self.add_table(value["caption"], value["widths"], value["rows"])

        if self._final_sect is not None:
            self._body.append(self._final_sect)

    def save(self, path):
        self.doc.core_properties.title = "影院订票管理系统课程实践报告"
        self.doc.core_properties.author = "宋子谦"
        self.doc.core_properties.subject = "数据库系统实践"
        self.doc.save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--use-map", action="store_true", help="使用 page_map.json 中的页码")
    args = parser.parse_args()

    os.makedirs(BUILD_DIR, exist_ok=True)
    page_map = {}
    if args.use_map and os.path.exists(PAGE_MAP):
        page_map = json.load(io.open(PAGE_MAP, encoding="utf-8"))
        print("已读取页码映射:", len(page_map), "条")

    blocks = parse_content()
    headings = collect_headings(blocks)
    io.open(os.path.join(BUILD_DIR, "headings.json"), "w", encoding="utf-8").write(
        json.dumps([{"level": l, "text": t} for l, t in headings], ensure_ascii=False, indent=1)
    )

    builder = Builder(page_map)
    builder.build(blocks)
    builder.save(OUT_DOCX)

    n_p = sum(1 for k, _ in blocks if k in ("p", "bullet", "number", "quote"))
    n_t = sum(1 for k, _ in blocks if k == "table")
    n_f = sum(1 for k, _ in blocks if k == "figure")
    n_c = sum(1 for k, _ in blocks if k == "code")
    print(f"生成完成: {OUT_DOCX}")
    print(f"标题 {len(headings)} 个（H1 {sum(1 for l,_ in headings if l==1)} / H2 {sum(1 for l,_ in headings if l==2)}），"
          f"段落 {n_p}，表格 {n_t}，图 {n_f}，代码块 {n_c}")


if __name__ == "__main__":
    main()
