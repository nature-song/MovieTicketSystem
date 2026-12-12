# -*- coding: utf-8 -*-
"""
把 DSH 会话记录整理成 Word 文档（附 Markdown 版）。
- 只保留真人消息（source=user）与助手正文，系统注入的上下文不收录
- 按轮次与 seq 还原时间线，代码块用等宽字体，用户发的截图一并嵌入
"""
import io
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:\userfiles\desktop\数据库实践"
SRC = os.path.join(ROOT, "_session_raw.jsonl")
OUT_DIR = os.path.join(ROOT, "docs", "08-对话记录")
os.makedirs(OUT_DIR, exist_ok=True)
DOCX = os.path.join(OUT_DIR, "8208240230-宋子谦-开发对话记录.docx")
MD = os.path.join(OUT_DIR, "8208240230-宋子谦-开发对话记录.md")

ATTACH_DIR = r"C:\Users\ASUS\.dsh\attachments\v1\objects"
TZ = timezone(timedelta(hours=8))
SESSION_ID = "session-dfd4a72b-95e3-4b8e-813f-3ec1553e5f05"

ACCENT = RGBColor(0xFF, 0x5F, 0x16)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
GRAY = RGBColor(0x66, 0x66, 0x66)


# ---------------- 解析会话 ----------------
records = []
with open(SRC, encoding="utf-8") as f:
    for line in f:
        try:
            records.append(json.loads(line))
        except Exception:
            continue


def resolve_image(attachment_id):
    """sha256:xxx -> 本地附件路径"""
    if not attachment_id or not attachment_id.startswith("sha256:"):
        return None
    h = attachment_id.split(":", 1)[1]
    p = os.path.join(ATTACH_DIR, h[:2], h)
    return p if os.path.exists(p) else None


turns = {}
order = []
current_turn = 0
session_created = None

for obj in records:
    t = obj.get("type")
    ts = obj.get("time")
    dt = datetime.fromtimestamp(ts / 1000, TZ) if ts else None

    if t == "session" and obj.get("createdAt"):
        session_created = datetime.fromtimestamp(obj["createdAt"] / 1000, TZ)

    if t == "turn/start":
        current_turn = (obj.get("data") or {}).get("turn") or (current_turn + 1)
        if current_turn not in turns:
            turns[current_turn] = {"start": dt, "items": [], "tools": 0}
            order.append(current_turn)
        continue

    if t == "user/message":
        data = obj.get("data") or {}
        if (data.get("source") or {}).get("kind") != "user":
            continue
        texts, images = [], []
        for c in data.get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "text":
                texts.append(c.get("text") or "")
            elif c.get("type") == "image":
                path = resolve_image((c.get("attachment") or {}).get("attachmentId"))
                if path:
                    images.append(path)
        turn = current_turn
        if turn not in turns:
            turns[turn] = {"start": dt, "items": [], "tools": 0}
            order.append(turn)
        turns[turn]["items"].append({
            "seq": obj.get("seq", 0), "role": "user", "time": dt,
            "text": "\n".join(texts).strip(), "images": images,
        })
        continue

    if t == "assistant/message":
        data = obj.get("data") or {}
        turn = data.get("turn") or current_turn
        content = (data.get("message") or {}).get("content") or []
        text = "\n".join(
            c.get("text") or "" for c in content
            if isinstance(c, dict) and c.get("type") == "text"
        ).strip()
        tools = sum(1 for c in content if isinstance(c, dict) and c.get("type") == "tool-call")
        if turn not in turns:
            turns[turn] = {"start": dt, "items": [], "tools": 0}
            order.append(turn)
        if text:
            turns[turn]["items"].append({
                "seq": obj.get("seq", 0), "role": "assistant", "time": dt, "text": text,
            })
        turns[turn]["tools"] += tools
        continue

# 按 seq 排序，统计
valid_turns = []
for n in sorted(order):
    tr = turns[n]
    if not tr["items"]:
        continue
    tr["items"].sort(key=lambda x: x["seq"])
    valid_turns.append({"turn": n, **tr})

user_count = sum(1 for t in valid_turns for i in t["items"] if i["role"] == "user")
tool_count = sum(t["tools"] for t in valid_turns)
total_chars = sum(len(i["text"]) for t in valid_turns for i in t["items"])
start_time = valid_turns[0]["start"] if valid_turns else session_created
end_time = max((i["time"] for t in valid_turns for i in t["items"] if i["time"]), default=start_time)

print(f"轮次 {len(valid_turns)} | 你的消息 {user_count} 条 | 工具调用 {tool_count} 次 | 正文 {total_chars} 字")


# ---------------- Word 排版工具 ----------------
def set_cn_font(run, name="微软雅黑", size=None, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def shade(paragraph, fill="F5F5F5"):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_cn_font(run, size=9, color=GRAY)


INLINE_REPLACERS = [
    (re.compile(r"\*\*\*(.+?)\*\*\*"), r"\1"),
    (re.compile(r"\*\*(.+?)\*\*"), r"\1"),
    (re.compile(r"__(.+?)__"), r"\1"),
    (re.compile(r"~~(.+?)~~"), r"\1"),
    (re.compile(r"(?<!\w)\*([^*\n]+)\*(?!\w)"), r"\1"),
    (re.compile(r"`([^`]+)`"), r"\1"),
]


def clean_inline(text):
    t = text
    for pat, rep in INLINE_REPLACERS:
        t = pat.sub(rep, t)
    # 链接 [文字](地址) -> 文字
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)
    return t


def add_code_block(doc, code):
    if not code.strip():
        return
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    shade(p)
    run = p.add_run(code.rstrip())
    set_cn_font(run, name="Consolas", size=8.5)


def add_markdown(doc, text):
    """把助手回复的 Markdown 转成 Word 段落"""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()

        # 代码块
        if line.strip().startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, "\n".join(buf))
            continue

        # 表格：连续以 | 开头的行整体当等宽块
        if line.strip().startswith("|"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                buf.append(lines[i].rstrip())
                i += 1
            add_code_block(doc, "\n".join(buf))
            continue

        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        # 分隔线
        if re.fullmatch(r"[-*_]{3,}", stripped):
            i += 1
            continue

        # 标题
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8 if level <= 2 else 6)
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(clean_inline(m.group(2)))
            set_cn_font(run, size=13 if level <= 2 else 11.5, bold=True, color=RGBColor(0x1F, 0x29, 0x37))
            i += 1
            continue

        # 引用
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(clean_inline(stripped.lstrip("> ").strip()))
            set_cn_font(run, size=10, color=GRAY)
            run.italic = True
            i += 1
            continue

        # 无序列表
        m = re.match(r"^[-*+]\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run("• " + clean_inline(m.group(1)))
            set_cn_font(run, size=10.5)
            i += 1
            continue

        # 有序列表
        m = re.match(r"^(\d+)[.)]\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(f"{m.group(1)}. " + clean_inline(m.group(2)))
            set_cn_font(run, size=10.5)
            i += 1
            continue

        # 普通段落
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(clean_inline(stripped))
        set_cn_font(run, size=10.5)
        i += 1


# ---------------- 构建 Word ----------------
doc = Document()

# 页面与默认样式
section = doc.sections[0]
section.page_width = Inches(8.27)
section.page_height = Inches(11.69)
section.top_margin = Inches(0.9)
section.bottom_margin = Inches(0.9)
section.left_margin = Inches(0.95)
section.right_margin = Inches(0.95)
add_page_number_footer(section)

normal = doc.styles["Normal"]
normal.font.name = "微软雅黑"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

# 封面
for _ in range(5):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("影院订票管理系统")
set_cn_font(run, size=26, bold=True, color=RGBColor(0x11, 0x18, 0x27))

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("开发对话记录")
set_cn_font(run, size=22, bold=True, color=ACCENT)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("8208240230　宋子谦")
set_cn_font(run, size=13, color=GRAY)

for _ in range(6):
    doc.add_paragraph()

meta = [
    ("会话编号", SESSION_ID),
    ("对话区间", f"{start_time:%Y-%m-%d %H:%M} 至 {end_time:%Y-%m-%d %H:%M}"),
    ("对话轮次", f"{len(valid_turns)} 轮"),
    ("你的发言", f"{user_count} 条"),
    ("助手回复", f"{sum(1 for t in valid_turns for i in t['items'] if i['role'] == 'assistant')} 段"),
    ("工具调用", f"{tool_count} 次"),
    ("正文字数", f"约 {total_chars / 10000:.1f} 万字"),
    ("导出时间", f"{datetime.now(TZ):%Y-%m-%d %H:%M}"),
]
table = doc.add_table(rows=len(meta), cols=2)
table.style = "Table Grid"
table.alignment = 1
for idx, (k, v) in enumerate(meta):
    c0, c1 = table.rows[idx].cells
    c0.width = Inches(1.4)
    c1.width = Inches(4.0)
    r0 = c0.paragraphs[0].add_run(k)
    set_cn_font(r0, size=10, bold=True)
    r1 = c1.paragraphs[0].add_run(v)
    set_cn_font(r1, size=10)

doc.add_page_break()

# 使用说明
p = doc.add_paragraph()
run = p.add_run("关于本记录")
set_cn_font(run, size=15, bold=True, color=RGBColor(0x11, 0x18, 0x27))

notes = [
    "本记录由开发过程中使用的 AI 编程助手（DeepSeek Harness）的会话日志自动导出，按时间顺序整理，未改动对话正文。",
    "只收录了双方的实际对话内容：系统自动注入的运行时上下文、技能目录、时间戳提醒等不属于对话，已略去。",
    "工具执行过程（读写文件、运行命令、执行测试等）不逐条展开，仅在每轮末尾统计调用次数，供了解开发过程。",
    "代码块与表格使用等宽字体排版；你发送的截图已嵌入原文位置。",
    "记录中出现的代码、测试脚本与文档均已保存到项目仓库，可在对应目录中查看完整内容。",
]
for n in notes:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("· " + n)
    set_cn_font(run, size=10, color=RGBColor(0x33, 0x33, 0x33))

# 目录（轮次索引）
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run("对话目录")
set_cn_font(run, size=15, bold=True)

for t in valid_turns:
    first_user = next((i for i in t["items"] if i["role"] == "user"), None)
    preview = ""
    if first_user and first_user["text"]:
        preview = first_user["text"].replace("\n", " ")[:38]
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(f"{t['start']:%m-%d %H:%M}　第 {t['turn']} 轮")
    set_cn_font(run, size=10, bold=True)
    if preview:
        run2 = p.add_run("　" + preview)
        set_cn_font(run2, size=10, color=GRAY)

doc.add_page_break()

# 正文
for t in valid_turns:
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(16)
    h.paragraph_format.space_after = Pt(6)
    run = h.add_run(f"第 {t['turn']} 轮")
    set_cn_font(run, size=15, bold=True, color=RGBColor(0x11, 0x18, 0x27))
    run2 = h.add_run(f"　{t['start']:%Y-%m-%d %H:%M}" if t["start"] else "")
    set_cn_font(run2, size=10, color=GRAY)

    for item in t["items"]:
        if item["role"] == "user":
            label = doc.add_paragraph()
            label.paragraph_format.space_before = Pt(8)
            label.paragraph_format.space_after = Pt(2)
            ts = f"　{item['time']:%H:%M}" if item["time"] else ""
            r = label.add_run("你" + ts)
            set_cn_font(r, size=11, bold=True, color=BLUE)
            for path in item.get("images", []):
                try:
                    pic = doc.add_paragraph()
                    pic.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    pic.add_run().add_picture(path, width=Inches(3.6))
                except Exception:
                    doc.add_paragraph("[图片无法嵌入]")
            if item["text"]:
                for line in item["text"].split("\n"):
                    if not line.strip():
                        continue
                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(2)
                    p.paragraph_format.left_indent = Inches(0.1)
                    run = p.add_run(line.strip())
                    set_cn_font(run, size=10.5, color=RGBColor(0x1F, 0x29, 0x37))
        else:
            add_markdown(doc, item["text"])

    if t["tools"]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        run = p.add_run(f"（本轮执行工具调用 {t['tools']} 次）")
        set_cn_font(run, size=9, color=GRAY)
        run.italic = True

doc.save(DOCX)
print("Word 已生成:", DOCX, round(os.path.getsize(DOCX) / 1024 / 1024, 1), "MB")

# ---------------- Markdown 版 ----------------
md = []
md.append("# 影院订票管理系统 · 开发对话记录\n")
md.append(f"- 学号姓名：8208240230　宋子谦")
md.append(f"- 会话编号：{SESSION_ID}")
md.append(f"- 对话区间：{start_time:%Y-%m-%d %H:%M} 至 {end_time:%Y-%m-%d %H:%M}")
md.append(f"- 轮次：{len(valid_turns)} 轮　你的发言：{user_count} 条　工具调用：{tool_count} 次")
md.append("\n---\n")
for t in valid_turns:
    md.append(f"\n## 第 {t['turn']} 轮　{t['start']:%Y-%m-%d %H:%M}\n")
    for item in t["items"]:
        if item["role"] == "user":
            if item.get("images"):
                md.append("（截图略，见 Word 版）\n")
            md.append(f"**你**：{item['text']}\n")
        else:
            md.append(f"**助手**：\n\n{item['text']}\n")
    if t["tools"]:
        md.append(f"\n> 本轮执行工具调用 {t['tools']} 次\n")
io.open(MD, "w", encoding="utf-8", newline="\n").write("\n".join(md))
print("Markdown 已生成:", MD, round(os.path.getsize(MD) / 1024, 1), "KB")
