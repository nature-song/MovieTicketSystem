# -*- coding: utf-8 -*-
"""
生成《数据库系统实践》答辩 PPT（约 4 分钟，9 页主讲 + 4 页备查）。

叙事主线：主要工作 → 数据库设计 → 规则下沉 → 扩展不改核心 → 死锁修复 → 实测 → 质量与边界。
亮点顺序（与答辩人口径一致）：实测驱动 → 死锁定位与修复 → 扩展不改核心代码。

运行：python scripts/tools/生成答辩PPT.py
输出：docs/10-答辩PPT/8208240230-宋子谦-答辩PPT.pptx
"""
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION, XL_TICK_MARK
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, "docs", "10-答辩PPT")
OUT_PPTX = os.path.join(OUT_DIR, "8208240230-宋子谦-答辩PPT.pptx")
SHOT = os.path.join(ROOT, "docs", "09-课程实践报告", "截图")
FIG = os.path.join(ROOT, "assets", "figures", "系统设计")
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

# ---------------- 配色 ----------------
INK = "0F172A"
INK2 = "1E293B"
BODY = "334155"
MUTED = "64748B"
FAINT = "94A3B8"
LINE = "E2E8F0"
CARD = "FFFFFF"
BG = "F6F7F9"
AMBER = "D97A1F"
AMBER_DARK = "A85712"
AMBER_SOFT = "FDF2E4"
TEAL = "0F766E"
TEAL_SOFT = "E7F4F1"
RED = "B83A34"
RED_SOFT = "FBEAE8"
BLUE = "2B5C8A"
BLUE_SOFT = "EDF3F9"
DARK_BG = "0B1322"
DARK_CARD = "152238"
DARK_LINE = "2A3A54"
DARK_TXT = "E2E8F0"
DARK_MUTED = "94A3B8"
FONT = "微软雅黑"
MONO = "Consolas"

SW, SH = 13.333, 7.5
ML = 0.62
CW = 12.09


# ---------------- 基础工具 ----------------
def style_run(run, size=11, bold=False, color=BODY, font=FONT, italic=False, mono=False):
    if mono:
        font = MONO
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rPr, qn(tag))
        el.set("typeface", font if not mono else FONT)


def rect(slide, x, y, w, h, fill=CARD, line=None, radius=None, line_w=0.9, dash=None):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None:
        s.adjustments[0] = radius
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = RGBColor.from_string(line)
        s.line.width = Pt(line_w)
        if dash:
            s.line.dash_style = dash
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    s.text_frame.text = ""
    return s


def text(slide, x, y, w, h, lines, size=11, color=BODY, bold=False, align=PP_ALIGN.LEFT,
         line=1.18, anchor=MSO_ANCHOR.TOP, after=2, wrap=True, font=FONT, mono=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(lines, str):
        lines = [lines]
    for i, item in enumerate(lines):
        if isinstance(item, str):
            d = {"t": item}
        else:
            d = dict(item)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = d.get("align", align)
        p.line_spacing = d.get("line", line)
        p.space_before = Pt(d.get("before", 0))
        p.space_after = Pt(d.get("after", after))
        runs = d.get("runs")
        if runs is None:
            runs = [(d.get("t", ""), {})]
        for t, ov in runs:
            r = p.add_run()
            r.text = t
            style_run(r, size=ov.get("size", d.get("size", size)),
                      bold=ov.get("bold", d.get("bold", bold)),
                      color=ov.get("color", d.get("color", color)),
                      font=ov.get("font", d.get("font", font)),
                      italic=ov.get("italic", False),
                      mono=ov.get("mono", d.get("mono", mono)))
    return box


def pill(slide, x, y, w, h, label, fill=AMBER_SOFT, color=AMBER_DARK, size=8.5, bold=True):
    s = rect(slide, x, y, w, h, fill=fill, line=None, radius=0.5)
    text(slide, x, y, w, h, label, size=size, color=color, bold=bold, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE, after=0)
    return s


def header(slide, tag, title, page):
    text(slide, ML, 0.36, 8.0, 0.26, tag, size=9.5, color=AMBER, bold=True, after=0)
    text(slide, 11.2, 0.36, 1.51, 0.26, page, size=9, color=FAINT, align=PP_ALIGN.RIGHT, after=0)
    text(slide, ML, 0.63, 11.95, 0.58, title, size=24, color=INK, bold=True, line=1.0, after=0)
    rect(slide, ML, 1.37, CW, 0.012, fill=LINE)


def footer(slide, label="数据库系统实践 · 影院订票管理系统 · 8208240230 宋子谦"):
    rect(slide, ML, 7.12, CW, 0.008, fill=LINE)
    text(slide, ML, 7.2, 9.0, 0.2, label, size=8, color=FAINT, after=0)
    text(slide, 11.2, 7.2, 1.51, 0.2, "影院订票管理系统", size=8, color=FAINT, align=PP_ALIGN.RIGHT, after=0)


def new_slide(prs, bg=BG):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(bg)
    return slide


def pic(slide, path, x, y, w, h, border=True, crop_bottom=None):
    p = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    if crop_bottom:
        p.crop_bottom = crop_bottom
    if border:
        p.line.color.rgb = RGBColor.from_string("CBD5E1")
        p.line.width = Pt(0.75)
    return p


def add_notes(slide, notes):
    slide.notes_slide.notes_text_frame.text = notes


def inject_ea(el):
    for tag in ("defRPr", "rPr", "endParaRPr"):
        for node in el.iter(A + tag):
            if node.find(A + "ea") is None:
                ea = etree.SubElement(node, A + "ea")
                ea.set("typeface", FONT)


def bar_chart(slide, x, y, w, h, cats, vals, colors, maxv=None, label_size=9.5, cat_size=9.5):
    """水平条形图；cats/vals 传从上到下的顺序，内部反转以匹配 pptx 的从下往上绘制。"""
    cats = list(reversed(cats))
    vals = list(reversed(vals))
    colors = list(reversed(colors))
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series("v", vals)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.has_title = False
    ch.has_legend = False
    ch.font.size = Pt(cat_size)
    ch.font.name = FONT
    ch.font.color.rgb = RGBColor.from_string(INK2)
    plot = ch.plots[0]
    plot.gap_width = 52
    plot.vary_by_categories = False
    ser = plot.series[0]
    for i, c in enumerate(colors):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(c)
        pt.format.line.fill.background()
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.font.size = Pt(label_size)
    dl.font.bold = True
    dl.font.name = FONT
    dl.font.color.rgb = RGBColor.from_string(INK)
    dl.number_format = "0"
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    cat_ax = ch.category_axis
    cat_ax.has_major_gridlines = False
    cat_ax.format.line.color.rgb = RGBColor.from_string(LINE)
    cat_ax.tick_labels.font.size = Pt(cat_size)
    cat_ax.tick_labels.font.color.rgb = RGBColor.from_string(INK2)
    cat_ax.tick_labels.font.name = FONT
    cat_ax.major_tick_mark = XL_TICK_MARK.NONE
    val_ax = ch.value_axis
    val_ax.has_major_gridlines = False
    val_ax.minimum_scale = 0
    if maxv:
        val_ax.maximum_scale = maxv
    val_ax.tick_label_position = XL_TICK_LABEL_POSITION.NONE
    val_ax.major_tick_mark = XL_TICK_MARK.NONE
    val_ax.format.line.fill.background()
    # 图表区保持透明/白色，嵌入白色卡片即可
    inject_ea(ch._chartSpace)
    return ch


# =====================================================================
#  Slide 1  封面
# =====================================================================
def slide_cover(prs):
    s = new_slide(prs, DARK_BG)
    # 装饰：右侧大圆与细线
    c = rect(s, 9.05, 0.72, 5.6, 5.6, fill="111C30", line=None, radius=0.5)
    rect(s, 0.62, 0.62, 0.9, 0.055, fill=AMBER)
    text(s, 0.62, 0.86, 7.2, 0.3, "数据库系统实践 · 课程设计答辩", size=11, color="F3B574", bold=True, after=0)
    text(s, 0.62, 1.62, 8.2, 0.95, "影院订票管理系统", size=46, color="FFFFFF", bold=True, line=1.0, after=0)
    text(s, 0.62, 2.66, 8.1, 0.85,
         ["主要工作与三个亮点：实测驱动、死锁修复、扩展不改核心", "——一套影院票务系统的数据库设计与并发控制实践"],
         size=17, color="C7D2E3", line=1.35, after=0)
    rect(s, 0.62, 3.82, 1.35, 0.035, fill=AMBER)
    text(s, 0.62, 4.18, 8.0, 0.34,
         "学号 8208240230　　宋子谦　　计科 2406　　指导教师 盛津芳",
         size=12.5, color="AEBBD0", after=0)
    text(s, 0.62, 4.66, 7.0, 0.3, "2026 年 12 月", size=11, color="7C8CA6", after=0)
    # 底部技术标签
    tags = ["MySQL 8.0", "Spring Boot 3.5", "MyBatis", "Vue 3 + TS", "JWT + BCrypt"]
    x = 0.62
    for t in tags:
        w = 0.32 + len(t) * 0.085
        rect(s, x, 6.35, w, 0.36, fill=None, line="33445F", radius=0.5)
        text(s, x, 6.35, w, 0.36, t, size=8.5, color="9FB0C8", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, after=0)
        x += w + 0.14

    # 右侧数字面板
    rect(s, 8.42, 1.42, 4.12, 4.72, fill=DARK_CARD, line=DARK_LINE, radius=0.055)
    text(s, 8.72, 1.68, 3.6, 0.26, "本次实践的关键数字", size=10, color="F3B574", bold=True, after=0)
    rect(s, 8.72, 2.02, 3.52, 0.008, fill=DARK_LINE)
    stats = [
        ("19", "张基表 · 71 个索引", "3 视图 · 4 触发器 · 2 存储过程 · 1 事件"),
        ("100", "并发读 · 0 错误", "混合 1150 QPS · P95 161 ms"),
        ("10 万", "订单 / 20 万日志实测", "2 万场次 · 库 124 MB"),
        ("5 项", "并发正确性全部通过", "抢座 · 领券 · 重复支付 · 并发下单"),
    ]
    ys = [2.22, 3.18, 4.14, 5.10]
    for (num, lab, sub), yy in zip(stats, ys):
        text(s, 8.72, yy, 1.28, 0.44, num, size=25, color="FFFFFF", bold=True, after=0)
        text(s, 10.02, yy + 0.02, 2.4, 0.26, lab, size=10.5, color="E2E8F0", bold=True, after=0)
        text(s, 10.02, yy + 0.29, 2.45, 0.24, sub, size=8.2, color="8194AE", after=0)
    text(s, 8.72, 6.28, 3.6, 0.26, "真实可运行系统：观众端 + 管理端", size=8.5, color="7C8CA6", after=0)

    add_notes(s, '[0:00–0:10] 各位老师好，我是计科 2406 的宋子谦，题目是影院订票管理系统。四分钟里我主要讲做了什么、数据库怎么设计，以及三个亮点：实测、死锁修复和扩展不改核心。')
    return s


# =====================================================================
#  Slide 2  项目概览
# =====================================================================
def slide_overview(prs):
    s = new_slide(prs)
    header(s, "01 / 主要工作", "主要工作：观众购票 + 影院经营，共用一套数据库", "02 / 09")

    # 左：业务线
    text(s, ML, 1.58, 5.8, 0.3, "两个角色 · 两条主线", size=11, color=AMBER_DARK, bold=True, after=0)
    rect(s, ML, 1.98, 5.78, 0.8, fill=CARD, line=LINE, radius=0.08)
    pill(s, ML + 0.18, 2.14, 0.86, 0.46, "观众端", fill=AMBER_SOFT, color=AMBER_DARK, size=9.5)
    text(s, ML + 1.18, 2.14, 4.45, 0.5,
         ["选片 → 选场 → 选座 → 用券 → 支付", "取票 / 退票 → 评价 · 买小食"],
         size=10, color=BODY, line=1.28, after=0)

    rect(s, ML, 2.9, 5.78, 0.8, fill=CARD, line=LINE, radius=0.08)
    pill(s, ML + 0.18, 3.06, 0.86, 0.46, "管理端", fill=BLUE_SOFT, color=BLUE, size=9.5)
    text(s, ML + 1.18, 3.06, 4.45, 0.5,
         ["影片 · 排片 · 订单 · 退票 · 卖品 · 优惠券", "统计 · 评论 · 用户 · 操作日志"],
         size=10, color=BODY, line=1.28, after=0)

    # 完成度
    text(s, ML, 3.96, 5.8, 0.88,
         [{"runs": [("42 个需求点", {"size": 12, "bold": True, "color": INK}),
                    ("　高优先级 22 项中 20 项完整；未实现 7 项里 6 项为低优先级", {"size": 8.8, "color": MUTED})], "after": 2},
          {"runs": [("30", {"size": 22, "bold": True, "color": TEAL}),
                    (" 已实现　　", {"size": 9.5, "color": MUTED}),
                    ("5", {"size": 22, "bold": True, "color": AMBER}),
                    (" 部分实现　　", {"size": 9.5, "color": MUTED}),
                    ("7", {"size": 22, "bold": True, "color": RED}),
                    (" 未实现", {"size": 9.5, "color": MUTED})], "after": 0}],
         size=10, line=1.15, after=2)

    # 扩展
    rect(s, ML, 4.96, 5.78, 0.86, fill=AMBER_SOFT, line=None, radius=0.08)
    text(s, ML + 0.18, 5.05, 5.42, 0.7,
         [{"runs": [("清单之外的扩展：", {"size": 9, "bold": True, "color": AMBER_DARK}),
                    ("卖品系统 · 多城市 · 券模板管理 · 二维码", {"size": 9, "color": "6B4A25"})], "after": 2},
          {"runs": [("头像 · 领券中心 · 智能排片 · 操作日志", {"size": 9, "color": "6B4A25"})], "after": 0}],
         size=9, line=1.22, after=0)

    text(s, ML, 5.86, 5.8, 0.26,
         "前后端分离 · 15 个业务模块 · 88 个接口 · 27 个页面",
         size=8.8, color=INK2, bold=True, after=0)
    text(s, ML, 6.14, 5.8, 0.28,
         "演示库：3 影院 · 18 影厅 · 1880 座 · 24 部影片 · 35 场 · 6 笔票务订单 · 1 笔卖品订单",
         size=8.2, color=MUTED, after=0)

    # 右：四张真实截图
    shots = [
        (os.path.join(SHOT, "u01-首页.png"), "观众端首页", None),
        (os.path.join(SHOT, "u03-选座.png"), "选座与用券", None),
        (os.path.join(SHOT, "a02-排片管理.png"), "管理端排片", None),
        (os.path.join(SHOT, "a05-数据统计.png"), "数据统计", 0.318),
    ]
    x0, y0, w, h, gx, gy = 6.72, 1.62, 2.82, 1.88, 0.14, 0.15
    for i, (path, label, crop) in enumerate(shots):
        cx = x0 + (i % 2) * (w + gx)
        cy = y0 + (i // 2) * (h + gy)
        rect(s, cx - 0.05, cy - 0.05, w + 0.1, h + 0.1, fill=CARD, line=LINE, radius=0.04)
        pic(s, path, cx, cy, w, h, border=False, crop_bottom=crop)
        pill(s, cx + 0.08, cy + 0.08, 0.44 + len(label) * 0.135, 0.27, label, fill=INK, color="FFFFFF", size=7.8)
    text(s, 6.72, 5.82, 5.8, 0.26, "系统真实运行界面：首页 · 选座用券 · 管理端排片 · 数据统计",
         size=8.5, color=MUTED, after=0)

    footer(s)
    add_notes(s, '[0:10–0:40] 系统分观众购票和影院经营两条线，右边是真实运行界面。需求清单 42 项完成 30 项、部分 5 项，高优先级 22 项里 20 项完整；另外做了卖品、多城市、券模板管理等扩展。技术上是前后端分离，15 个业务模块、88 个接口。')
    return s


# =====================================================================
#  Slide 3  架构
# =====================================================================
def slide_extension(prs):
    s = new_slide(prs)
    header(s, "04 / 扩展与维护", "亮点：加功能不改核心——卖品、多城市、券模板", "05 / 09")

    cards = [
        ("卖品系统 · 方案 B", "3 张新表，独立成单",
         "商品 / 卖品订单 / 卖品明细独立状态机与取货码；不塞进 t_order，避免把“没有座位、没有锁座、没有开场前退票”的流程硬塞进票务状态机。", AMBER_DARK, AMBER_SOFT),
        ("多城市", "只加字段与查询条件",
         "t_cinema 增加 city 字段，顶栏城市切换并持久化；影院、场次按城市过滤，接口与页面同步支持。", TEAL, TEAL_SOFT),
        ("券模板管理（F-37）", "复用 t_coupon，新增管理端",
         "新增管理端接口与页面，支持新建、编辑、停发；“已领取锁定”规则防止模板被改后历史券口径变化。", BLUE, BLUE_SOFT),
    ]
    yy = 1.62
    for title, sub, desc, col, soft in cards:
        rect(s, ML, yy, 6.5, 1.5, fill=CARD, line=LINE, radius=0.07)
        rect(s, ML, yy, 0.07, 1.5, fill=col, line=None, radius=0.5)
        text(s, ML + 0.22, yy + 0.14, 6.1, 0.28, title, size=11.5, color=INK, bold=True, after=0)
        text(s, ML + 0.22, yy + 0.46, 6.1, 0.26, sub, size=9.2, color=col, bold=True, after=0)
        text(s, ML + 0.22, yy + 0.78, 6.06, 0.62, desc, size=8.6, color=MUTED, line=1.25, after=0)
        yy += 1.66

    # 右：为什么能做到不改核心
    rx, rw = 7.42, 5.29
    rect(s, rx, 1.62, rw, 3.06, fill=CARD, line=LINE, radius=0.07)
    text(s, rx + 0.2, 1.76, rw - 0.4, 0.28, "为什么能做到“不改核心”", size=11, color=AMBER_DARK, bold=True, after=0)
    why = [
        ("只加不改", "新功能优先新表、新字段、新模块，不改变既有表的语义与约束。"),
        ("分层收益", "Controller → Service → Mapper，跨模块只调 Service；卖品接入时票务核心代码未改。"),
        ("数据库同一原则", "卖品 3 表只挂在影院、用户上，不动 t_order / t_order_item 的唯一索引与触发器。"),
    ]
    yy = 2.16
    for t1, t2 in why:
        text(s, rx + 0.2, yy, rw - 0.4, 0.78,
             [{"runs": [("· " + t1, {"size": 9.8, "bold": True, "color": INK})], "after": 2},
              {"runs": [(t2, {"size": 8.8, "color": MUTED})], "after": 0}],
             size=9, line=1.25, after=0)
        yy += 0.82

    rect(s, rx, 4.86, rw, 1.32, fill=INK, line=None, radius=0.07)
    text(s, rx + 0.22, 5.0, rw - 0.44, 0.3, "改动量", size=9.5, color="F3B574", bold=True, after=0)
    text(s, rx + 0.22, 5.32, rw - 0.44, 0.72,
         [{"runs": [("新增 3 表 + 独立接口与页面；", {"size": 10.5, "color": "FFFFFF", "bold": True})], "after": 2},
          {"runs": [("票务核心代码 0 行修改，回归测试保持全绿。", {"size": 10.5, "color": "F3B574", "bold": True})], "after": 0}],
         size=10.5, line=1.3, after=0)

    text(s, ML, 6.5, 12.0, 0.3,
         "架构依据：前后端分离、15 个业务模块、88 个接口；扩展遵循同一套分层与“只加不改”约定（见 ARCHITECTURE.md）。",
         size=8.4, color=MUTED, after=0)
    footer(s)
    add_notes(s, '[1:40–2:10] 第三个亮点是扩展不改核心。卖品按方案 B 用三张新表独立成单，不塞进票务订单；多城市只加字段和查询条件；券模板管理复用原表、只加管理端。因为分层和“只加不改”的约定，票务核心代码零修改，回归测试依然全绿。')
    return s


# =====================================================================
#  Slide 4  数据库设计
# =====================================================================
def slide_db_design(prs):
    s = new_slide(prs)
    header(s, "02 / 数据库设计", "数据库设计：19 张表，5 个业务域", "03 / 09")

    def panel(x, y, w, h, title, tables, sub, color=TEAL, soft=TEAL_SOFT, dashed=False):
        rect(s, x, y, w, h, fill=CARD, line=(color if not dashed else AMBER), radius=0.07,
             dash=MSO_LINE.DASH if dashed else None, line_w=1.0)
        rect(s, x, y, w, 0.34, fill=soft, line=None, radius=None)
        text(s, x + 0.12, y + 0.05, w - 0.2, 0.26, title, size=9.2, color=color, bold=True, after=0)
        ty = y + 0.44
        for t in tables:
            text(s, x + 0.14, ty, w - 0.24, 0.24, t, size=9.2, color=INK, bold=True, font=MONO, after=0)
            ty += 0.24
        if sub:
            sy = y + 0.44 + len(tables) * 0.24 + 0.04
            text(s, x + 0.14, sy, w - 0.24, 0.34, sub, size=8.0, color=MUTED, line=1.18, after=0)

    # 左：影院资源 / 影片排片 / 会员营销
    panel(0.72, 1.60, 2.16, 1.44, "影院资源 · 3 表", ["t_cinema", "t_hall", "t_seat"], "影院 → 影厅 → 座位", TEAL, TEAL_SOFT)
    panel(0.72, 3.18, 2.16, 1.32, "影片排片 · 2 表", ["t_movie", "t_schedule"], "影片 × 影厅 × 时间", TEAL, TEAL_SOFT)
    panel(0.72, 4.60, 2.16, 1.55, "会员营销 · 3 表", ["t_member_level", "t_coupon", "t_user_coupon"], "等级折扣 · 领券 · 用券", BLUE, BLUE_SOFT)

    # 中：交易
    panel(3.36, 2.15, 2.32, 2.45, "交易 · 5 表（核心）", ["t_user", "t_order ★", "t_order_item", "t_payment", "t_refund"],
          "订单为核心；明细同时是票务明细与座位占用", AMBER, AMBER_SOFT)

    # 右：互动与管理 / 卖品扩展
    panel(6.16, 1.60, 2.38, 1.72, "互动与管理 · 3 表", ["t_comment", "t_admin", "t_operation_log"], "每人每片一条评价；操作留痕", TEAL, TEAL_SOFT)
    panel(6.16, 3.56, 2.38, 1.86, "卖品 · 3 表（扩展）", ["t_product", "t_concession_order", "t_concession_item"],
          "方案 B：独立订单、库存与取货码，不动票务状态机", AMBER, AMBER_SOFT, dashed=True)

    # 连线（细线 + 标签）
    def arrow(x1, y1, x2, y2, label="", color="94A3B8"):
        conn = s.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        conn.line.color.rgb = RGBColor.from_string(color)
        conn.line.width = Pt(1.1)
        ln = conn.line._get_or_add_ln()
        tail = etree.SubElement(ln, A + "tailEnd")
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            text(s, mx - 0.42, my - 0.28, 0.9, 0.22, label, size=7.8, color=MUTED, align=PP_ALIGN.CENTER, after=0)

    arrow(2.88, 2.42, 3.36, 2.86, "影厅")
    arrow(2.88, 3.80, 3.36, 3.62, "场次")
    arrow(2.88, 5.20, 3.36, 4.20, "用券")
    arrow(5.68, 2.55, 6.16, 2.55, "评价")

    # 右侧说明
    rx, rw = 8.86, 3.85
    text(s, rx, 1.60, rw, 0.28, "设计取舍", size=10.5, color=AMBER_DARK, bold=True, after=0)
    notes1 = [
        ("5 个业务域按业务生命周期划", "卖品 3 表单独成单，避免把“没有座位、没有锁座、没有开场前退票”的流程硬塞进订单状态机。"),
        ("主键与业务编号分开", "自增 BIGINT 做主键（聚簇索引顺序写）；订单号、取票码、手机号等业务编号另建唯一索引兜底。"),
        ("3NF + 两处有意的快照冗余", "订单明细存下单时的单价与优惠分摊；卖品明细存名称与价格快照，改价不影响历史订单。"),
    ]
    yy = 1.96
    for t1, t2 in notes1:
        text(s, rx, yy, rw, 0.92,
             [{"runs": [("· " + t1, {"size": 9.6, "bold": True, "color": INK})], "after": 2},
              {"runs": [(t2, {"size": 8.6, "color": MUTED})], "after": 0}],
             size=9, line=1.25, after=0)
        yy += 0.92

    rect(s, rx, 4.78, rw, 1.92, fill=BLUE_SOFT, line=None, radius=0.07)
    text(s, rx + 0.16, 4.88, rw - 0.3, 0.26, "联系与索引的两个关键点", size=9.5, color=BLUE, bold=True, after=0)
    text(s, rx + 0.16, 5.20, rw - 0.32, 1.42,
         [{"runs": [("订单明细 = 票务明细 + 座位占用", {"size": 8.7, "bold": True, "color": INK2})], "after": 1},
          {"runs": [("唯一索引建在 t_order_item 上，订单只负责状态与金额。", {"size": 8.4, "color": "334155"})], "after": 5},
          {"runs": [("用户券通过 t_user_coupon.order_id 关联订单", {"size": 8.7, "bold": True, "color": INK2})], "after": 1},
          {"runs": [("t_order.user_coupon_id 保留未用；写统计 SQL 时踩过这个坑。", {"size": 8.4, "color": "334155"})], "after": 0}],
         size=8.5, line=1.22, after=0)

    text(s, ML, 6.55, 8.0, 0.24, "完整 E-R 图与 19 张表字段清单见系统设计报告第 4—5 章；备查 A 页附全局 E-R。",
         size=8.2, color=MUTED, after=0)

    footer(s)
    add_notes(s, '[0:40–1:05] 数据库 19 张表按业务域分五块，交易是核心。主键用自增，订单号、取票码等业务编号另建唯一索引；整体 3NF，只有两处有意的快照冗余——订单明细存下单时单价与优惠分摊、卖品明细存名称价格，改价不影响历史订单。')
    return s


# =====================================================================
#  Slide 5  约束与对象
# =====================================================================
def slide_constraints(prs):
    s = new_slide(prs)
    header(s, "03 / 关键设计", "把规则写进数据库：唯一索引、触发器、存储过程", "04 / 09")

    chips = [("19", "基表"), ("71", "索引"), ("24", "外键"), ("14", "CHECK"), ("4", "触发器"), ("2", "存储过程"), ("1", "定时事件"), ("3", "视图")]
    cw = (CW - 0.7) / 8
    for i, (n, lab) in enumerate(chips):
        cx = ML + i * (cw + 0.1)
        rect(s, cx, 1.58, cw, 0.66, fill=CARD, line=LINE, radius=0.09)
        text(s, cx, 1.63, cw, 0.32, n, size=16, color=INK, bold=True, align=PP_ALIGN.CENTER, after=0)
        text(s, cx, 1.96, cw, 0.22, lab, size=8.2, color=MUTED, align=PP_ALIGN.CENTER, after=0)

    cards = [
        ("R-01 防超卖", "唯一索引兜底，不靠“先查后插”",
         "uk_schedule_seat(schedule_id, seat_id, hold_flag)：占用时 hold_flag = 1，取消/退款置 NULL 释放，历史明细仍保留；并发冲突整单回滚返回 3002。"),
        ("R-02 锁座", "15 分钟过期 + 每分钟事件",
         "下单写 expire_time；事件把超时未支付订单置为已取消，订单更新触发器再释放座位、回退 seat_sold，不占应用线程。"),
        ("派生数据", "积分、会员、评分交给触发器",
         "支付成功：累计积分与消费，并按累计消费升级会员；评论新增/变更：重算影片评论数与平均分；退款：回退积分与券。"),
        ("跨表事务", "退票审核、批量排片用存储过程",
         "sp_audit_refund 在一个事务里改退票单与订单状态，连带释放座位、退券、退积分；sp_generate_schedules 冲突时整批回滚。"),
    ]
    yy = 2.44
    for badge, title, desc in cards:
        rect(s, ML, yy, 6.06, 0.98, fill=CARD, line=LINE, radius=0.08)
        pill(s, ML + 0.14, yy + 0.13, 0.94, 0.28, badge, fill=AMBER_SOFT, color=AMBER_DARK, size=8.4)
        text(s, ML + 1.18, yy + 0.1, 4.74, 0.28, title, size=10, color=INK, bold=True, after=0)
        text(s, ML + 1.18, yy + 0.38, 4.72, 0.54, desc, size=8.5, color=MUTED, line=1.22, after=0)
        yy += 1.08

    # 右侧代码
    def code_block(x, y, w, h, lines):
        rect(s, x, y, w, h, fill=INK, line=None, radius=0.06)
        text(s, x + 0.18, y + 0.12, w - 0.36, h - 0.2, lines, size=8.2, color=DARK_TXT, line=1.32, after=0, mono=True)

    text(s, 6.9, 2.34, 5.8, 0.26, "关键 SQL / 触发器（节选）", size=9.5, color=MUTED, bold=True, after=0)
    code_block(6.9, 2.62, 5.82, 1.7, [
        {"runs": [("-- 同场同座唯一：hold_flag = 1 占用，NULL 释放", {"color": "7C8CA6"})], "after": 0},
        {"runs": [("UNIQUE KEY uk_schedule_seat", {"color": "F3B574"}), (" (schedule_id, seat_id, hold_flag)", {"color": DARK_TXT})], "after": 0},
        {"runs": [("", {})], "after": 0},
        {"runs": [("-- 超时未支付：每分钟置为已取消，触发器释放座位", {"color": "7C8CA6"})], "after": 0},
        {"runs": [("CREATE EVENT ev_cancel_expired_order", {"color": "F3B574"})], "after": 0},
        {"runs": [("  ON SCHEDULE EVERY 1 MINUTE DO", {"color": DARK_TXT})], "after": 0},
        {"runs": [("  UPDATE t_order SET status = 3", {"color": DARK_TXT})], "after": 0},
        {"runs": [("  WHERE status = 0 AND expire_time < NOW();", {"color": DARK_TXT})], "after": 0},
    ])
    code_block(6.9, 4.44, 5.82, 1.72, [
        {"runs": [("-- 支付成功：累计积分与消费，按累计消费升级会员", {"color": "7C8CA6"})], "after": 0},
        {"runs": [("IF NEW.status = 1 AND OLD.status = 0 THEN", {"color": "F3B574"})], "after": 0},
        {"runs": [("  UPDATE t_user", {"color": DARK_TXT})], "after": 0},
        {"runs": [("  SET points = points + FLOOR(NEW.pay_amount),", {"color": DARK_TXT})], "after": 0},
        {"runs": [("      total_consume = total_consume + NEW.pay_amount", {"color": DARK_TXT})], "after": 0},
        {"runs": [("  WHERE id = NEW.user_id;", {"color": DARK_TXT})], "after": 0},
        {"runs": [("  -- 再按 t_member_level.min_consume 选等级写回", {"color": "7C8CA6"})], "after": 0},
        {"runs": [("END IF;", {"color": "F3B574"})], "after": 0},
    ])
    text(s, 6.9, 6.28, 5.82, 0.5,
         [{"runs": [("规则落到数据库之后，换一个入口改订单，座位、积分、评分也不会漏；代价是触发器不如 Java 好调试。", {"size": 8.8, "color": "6B4A25"})], "after": 0}],
         size=8.8, line=1.25, after=0)

    footer(s)
    add_notes(s, '[1:05–1:40] 设计上最关键的一点是把规则尽量落到数据库：防超卖靠 (schedule_id, seat_id, hold_flag) 唯一索引，占用为 1、取消或退款置 NULL，既防重又保留历史；锁座 15 分钟由每分钟事件清理；积分、会员升级、评分、座位释放交给触发器；退票审核和批量排片用存储过程保证事务。这样换个入口改数据也不会漏。')
    return s


# =====================================================================
#  Slide 6  并发与死锁
# =====================================================================
def slide_concurrency(prs):
    s = new_slide(prs)
    header(s, "05 / 并发与正确性", "亮点：死锁根因定位与修复——先锁父行，消除锁升级", "06 / 09")

    # 左：正确性
    text(s, ML, 1.58, 4.6, 0.28, "并发正确性 5 项（全部通过）", size=10.5, color=TEAL, bold=True, after=0)
    rows = [
        ("10 人抢 1 个座位", "成功 1 · 冲突 9（3002）· 占座记录 1"),
        ("10 人抢同 2 个座位", "成功 1 · 失败 9 · 占座记录 2"),
        ("10 人抢 5 张券", "成功 5 · 拒绝 5 · 剩余 0"),
        ("同一订单 10 并发支付", "成功 1 · 拒绝 9（3005）· 流水 1 · 积分 +57"),
        ("10 人并发下单不同座位", "10/10 成功 · 总耗时 139 ms"),
    ]
    yy = 1.98
    for t1, t2 in rows:
        rect(s, ML, yy, 4.62, 0.68, fill=CARD, line=LINE, radius=0.08)
        rect(s, ML, yy + 0.12, 0.06, 0.44, fill=TEAL, line=None, radius=0.5)
        text(s, ML + 0.2, yy + 0.09, 4.3, 0.26, t1, size=9.6, color=INK, bold=True, after=0)
        text(s, ML + 0.2, yy + 0.35, 4.3, 0.26, t2, size=8.4, color=MUTED, after=0)
        yy += 0.78

    rect(s, ML, 5.96, 4.62, 0.96, fill=TEAL_SOFT, line=None, radius=0.08)
    text(s, ML + 0.16, 6.04, 4.32, 0.84,
         [{"runs": [("口径：", {"size": 8.3, "bold": True, "color": TEAL}),
                    ("成功数 = 资源数——1 座 1 单、5 券 5 人、1 单 1 条流水；100 并发读 0 错误。", {"size": 8.3, "color": "285E59"})], "after": 3},
          {"runs": [("代价：", {"size": 8.3, "bold": True, "color": TEAL}),
                    ("同场次下单串行化；10 单 139 ms。更高吞吐可把 seat_sold 移出触发器或加队列。", {"size": 8.3, "color": "285E59"})], "after": 0}],
         size=8.3, line=1.22, after=0)

    # 右：根因
    rx = 5.42
    text(s, rx, 1.58, 7.3, 0.28, "死锁根因（InnoDB 死锁日志 + 复现）", size=10.5, color=RED, bold=True, after=0)
    # 事务 A / B
    for i, lab in enumerate(["下单事务 A", "下单事务 B"]):
        y = 1.94 + i * 0.62
        rect(s, rx, y, 0.92, 0.48, fill=RED_SOFT, line=None, radius=0.08)
        text(s, rx, y, 0.92, 0.48, lab, size=8.2, color=RED, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, after=0)
        rect(s, rx + 1.0, y, 2.28, 0.48, fill=CARD, line=LINE, radius=0.08)
        text(s, rx + 1.08, y + 0.05, 2.12, 0.38,
             [{"runs": [("INSERT t_order", {"size": 8.6, "bold": True, "color": INK})], "after": 0},
              {"runs": [("外键给 t_schedule 行加 S 锁", {"size": 7.6, "color": MUTED})], "after": 0}], size=8, line=1.08, after=0)
        # 箭头
        conn = s.shapes.add_connector(1, Inches(rx + 3.28), Inches(y + 0.24), Inches(rx + 3.72), Inches(y + 0.24))
        conn.line.color.rgb = RGBColor.from_string("94A3B8")
        conn.line.width = Pt(1.1)
        rect(s, rx + 3.72, y, 2.85, 0.48, fill=AMBER_SOFT, line=None, radius=0.08)
        text(s, rx + 3.8, y + 0.05, 2.7, 0.38,
             [{"runs": [("触发器 UPDATE seat_sold", {"size": 8.6, "bold": True, "color": AMBER_DARK})], "after": 0},
              {"runs": [("要 X 锁，但前面已持 S 锁", {"size": 7.6, "color": "6B4A25"})], "after": 0}], size=8, line=1.08, after=0)
    text(s, rx, 3.20, 7.24, 0.32,
         "两事务各持 S 锁、再等 X 锁 → 互相等待；支付同理：INSERT t_payment 外键给 t_order 行加 S 锁，随后 UPDATE t_order 又要 X 锁。",
         size=8.2, color=MUTED, line=1.2, after=0)

    # 修复
    text(s, rx, 3.58, 7.3, 0.28, "修复：先锁父行，再操作子行", size=10.5, color=TEAL, bold=True, after=0)
    rect(s, rx, 3.92, 7.24, 1.02, fill=INK, line=None, radius=0.06)
    text(s, rx + 0.18, 4.0, 6.95, 0.9,
         [{"runs": [("-- 下单事务第一步：同一场次下单在此排队", {"size": 8, "color": "7C8CA6", "mono": True})], "after": 0},
          {"runs": [("SELECT id FROM t_schedule WHERE id = ? FOR UPDATE;", {"size": 8.4, "color": "F3B574", "mono": True})], "after": 2},
          {"runs": [("-- 支付事务第一步：同一订单并发支付排队，后面读到已支付返回 3005", {"size": 8, "color": "7C8CA6", "mono": True})], "after": 0},
          {"runs": [("SELECT id FROM t_order WHERE id = ? AND user_id = ? FOR UPDATE;", {"size": 8.4, "color": "F3B574", "mono": True})], "after": 0}],
         size=8, line=1.2, after=0)
    text(s, rx, 4.98, 7.24, 0.24, "后续外键检查与触发器更新复用同一把 X 锁，不再升级；抢座仍由唯一索引兜底。",
         size=8.3, color=MUTED, after=0)

    # 前后对比
    text(s, rx, 5.32, 7.3, 0.26, "修复前后（同一套脚本复跑）", size=9.5, color=AMBER_DARK, bold=True, after=0)
    cols = [(rx, 2.42, "场景"), (rx + 2.46, 2.34, "修复前"), (rx + 4.84, 2.4, "修复后")]
    for cx, cw2, lab in cols:
        text(s, cx, 5.62, cw2, 0.24, lab, size=8.2, color=MUTED, bold=True, after=0)
    cmp_rows = [
        ("10 人抢 1 座", "1 成功 · 4 冲突 · 5 死锁", "1 成功 · 9 冲突 · 0 死锁"),
        ("同一订单 10 并发支付", "1 成功 · 8 死锁", "1 成功 · 9 状态拒绝 · 流水 1"),
        ("10 人不同座下单", "2/10 成功 · 8 死锁", "10/10 成功 · 139 ms"),
    ]
    yy = 5.88
    for a, b, c in cmp_rows:
        rect(s, rx, yy, 7.24, 0.32, fill=CARD, line=None, radius=0.04)
        text(s, rx + 0.08, yy + 0.06, 2.3, 0.24, a, size=8.2, color=INK, bold=True, after=0)
        text(s, rx + 2.46, yy + 0.06, 2.32, 0.24, b, size=8.0, color=RED, after=0)
        text(s, rx + 4.84, yy + 0.06, 2.36, 0.24, c, size=8.0, color=TEAL, bold=True, after=0)
        yy += 0.35

    footer(s)
    add_notes(s, '[2:10–2:55] 第二个亮点是死锁的定位与修复。下单时外键先给场次行加 S 锁，触发器又要 X 锁更新 seat_sold，两个事务各持 S 锁再等 X 锁就互相等待，支付同理。修复是事务第一步先 SELECT FOR UPDATE 锁住父行，后续复用同一把 X 锁。同一套脚本复跑：修复前 10 人不同座只有 2 单成功、8 起死锁；修复后 10 单全成、139 毫秒，抢座仍由唯一索引兜底。')
    return s


# =====================================================================
#  Slide 7  性能与优化
# =====================================================================
def slide_perf(prs):
    s = new_slide(prs)
    header(s, "06 / 性能实测", "亮点：实测驱动——100 并发稳定，10 万单暴露优化点", "07 / 09")

    # 左图
    rect(s, ML, 1.58, 5.82, 2.86, fill=CARD, line=LINE, radius=0.06)
    text(s, ML + 0.18, 1.68, 5.4, 0.26, "100 并发读：QPS（每档 5 秒）", size=10, color=INK, bold=True, after=0)
    bar_chart(s, ML + 0.06, 1.98, 5.7, 2.08,
              ["我的订单", "场次列表", "混合场景", "影片列表", "座位图"],
              [1657, 1560, 1150, 857, 821],
              [TEAL, TEAL, AMBER, TEAL, TEAL], maxv=1900)
    text(s, ML + 0.18, 4.08, 5.46, 0.26, "混合 100 并发：1150 QPS · P95 161 ms · 错误 0 · 带宽峰值约 69 Mbps",
         size=8.5, color=MUTED, after=0)

    # 右图
    rect(s, 6.55, 1.58, 6.16, 2.86, fill=CARD, line=LINE, radius=0.06)
    text(s, 6.73, 1.68, 5.8, 0.26, "10 万订单：接口平均耗时（ms）", size=10, color=INK, bold=True, after=0)
    bar_chart(s, 6.61, 1.98, 6.04, 2.08,
              ["按手机号", "概览", "票房趋势", "管理端订单", "我的订单", "用户端浏览"],
              [2251, 1373, 925, 880, 474, 20],
              [RED, RED, RED, RED, AMBER, TEAL], maxv=2650)
    text(s, 6.73, 4.08, 5.8, 0.26, "用户端浏览 15~30 ms；管理端订单 0.87~2.25 s；统计 0.8~1.4 s",
         size=8.5, color=MUTED, after=0)

    # 底部：实测结论与优化去向（弱化未落地的优化细节，完整清单见备查 B）
    rect(s, ML, 4.58, 12.09, 1.32, fill=CARD, line=LINE, radius=0.06)
    text(s, ML + 0.2, 4.7, 11.7, 0.28, "实测说明了什么", size=10.5, color=AMBER_DARK, bold=True, after=0)
    text(s, ML + 0.2, 5.04, 11.66, 0.74,
         [{"runs": [("· 读链路在 100 并发下零错误；10 万订单下观众端浏览仍是 15~30 ms，慢的主要集中在管理端订单与统计。", {"size": 9.2, "color": BODY})], "after": 3},
          {"runs": [("· 慢查询已用执行计划定位到具体原因（缺索引、DATE() 失效、前导 % LIKE、统计实时聚合），优化清单与预期见备查 B。", {"size": 9.2, "color": BODY})], "after": 0}],
         size=9.2, line=1.3, after=0)

    rect(s, ML, 6.06, 12.09, 0.56, fill=TEAL_SOFT, line=None, radius=0.06)
    text(s, ML + 0.2, 6.16, 11.66, 0.36,
         [{"runs": [("本轮优先修正确性（死锁）；", {"size": 9, "bold": True, "color": TEAL}),
                    ("性能优化按清单后续落地并复跑 10 万单验证，不在答辩前临时改表。", {"size": 9, "color": "285E59"})], "after": 0}],
         size=9, line=1.2, after=0)

    footer(s)
    add_notes(s, '[2:55–3:30] 第一个亮点是实测驱动。100 并发读全部零错误，混合场景约 1150 QPS、P95 161 毫秒。我又造了 2 万场、10 万订单和 20 万日志：观众端浏览仍是十几到三十毫秒，但管理端订单和统计慢到秒级。慢查询已经用执行计划定位到缺索引、DATE 函数失效、前导百分号 LIKE 等原因，优化清单放在备查页，本轮优先保证正确性。')
    return s


# =====================================================================
#  Slide 8  质量保障与不足
# =====================================================================
def slide_quality(prs):
    s = new_slide(prs)
    header(s, "07 / 质量与边界", "质量与边界：证据可复现，边界说清楚", "08 / 09")

    text(s, ML, 1.58, 5.9, 0.28, "已经有的证据", size=10.5, color=TEAL, bold=True, after=0)
    ev = [
        ("246 项", "接口用例全部通过", "基础回归 141 + 补充 11 / 33 / 5 / 56；覆盖设计报告 42 个接口中的 41 个与扩展接口"),
        ("100 并发", "零错误 · 5 项正确性全过", "抢座、领券、重复支付、并发下单；混合 1150 QPS、P95 161 ms"),
        ("10 万单", "19 个接口 · 4 个阶段", "2 万场次、20 万日志；慢 SQL 采集到执行计划，测试后清理回基线"),
        ("26 个页面", "加载检查 · 控制台 0 报错", "观众端 11 个 + 管理端 15 个；17 个测试脚本、一键启停与数据复位"),
    ]
    for i, (big, t1, t2) in enumerate(ev):
        cx = ML + (i % 2) * 3.06
        cy = 1.98 + (i // 2) * 1.96
        rect(s, cx, cy, 2.94, 1.82, fill=CARD, line=LINE, radius=0.07)
        text(s, cx + 0.18, cy + 0.16, 2.58, 0.42, big, size=22, color=INK, bold=True, after=0)
        text(s, cx + 0.18, cy + 0.62, 2.58, 0.26, t1, size=9.8, color=AMBER_DARK, bold=True, after=0)
        text(s, cx + 0.18, cy + 0.94, 2.58, 0.78, t2, size=8.3, color=MUTED, line=1.25, after=0)

    rect(s, ML, 5.96, 5.94, 0.7, fill=TEAL_SOFT, line=None, radius=0.07)
    text(s, ML + 0.16, 6.06, 5.62, 0.5,
         [{"runs": [("可复现：", {"size": 8.5, "bold": True, "color": TEAL}),
                    ("测试脚本、原始结果 JSON、测试报告、性能测试报告、53 页实践报告都在仓库；数据带标记，结束自动清理。", {"size": 8.5, "color": "285E59"})], "after": 0}],
         size=8.5, line=1.25, after=0)

    # 右：边界与下一步（详细清单放备查 D，正文只保留结论）
    rx = 6.95
    text(s, rx, 1.58, 5.76, 0.28, "边界与下一步", size=10.5, color=AMBER_DARK, bold=True, after=0)
    rect(s, rx, 1.98, 5.76, 1.62, fill=CARD, line=LINE, radius=0.07)
    text(s, rx + 0.2, 2.12, 5.36, 1.34,
         [{"runs": [("· 未实现 7 项中 6 项为低优先级，唯一中优先级是找回密码；", {"size": 9.4, "color": BODY})], "after": 3},
          {"runs": [("· 200 并发、移动端与多浏览器尚未验证，压测与服务端同机；", {"size": 9.4, "color": BODY})], "after": 3},
          {"runs": [("· 性能优化与安全加固列入后续，不在答辩前临时改表。", {"size": 9.4, "color": BODY})], "after": 0}],
         size=9.4, line=1.35, after=0)

    rect(s, rx, 3.78, 5.76, 1.06, fill=BLUE_SOFT, line=None, radius=0.07)
    text(s, rx + 0.2, 3.9, 5.36, 0.82,
         [{"runs": [("下一步：", {"size": 9.4, "bold": True, "color": BLUE}),
                    ("先落地订单索引与统计汇总表并复跑 10 万单；再做低权限账号、令牌管理、登录限流；最后补验证码与积分抵扣。", {"size": 9.4, "color": "2F4E6B"})], "after": 0}],
         size=9.4, line=1.3, after=0)

    rect(s, rx, 5.02, 5.76, 1.64, fill=CARD, line=LINE, radius=0.07)
    text(s, rx + 0.2, 5.14, 5.36, 0.28, "材料清单", size=10, color=AMBER_DARK, bold=True, after=0)
    text(s, rx + 0.2, 5.48, 5.36, 1.0,
         [{"runs": [("53 页课程实践报告 · 系统设计报告 · 需求分析报告", {"size": 9.2, "color": BODY})], "after": 3},
          {"runs": [("17 个测试脚本与原始 JSON · 性能测试报告", {"size": 9.2, "color": BODY})], "after": 3},
          {"runs": [("完整不足与未验证清单：备查 D；慢 SQL 与优化：备查 B", {"size": 9.2, "color": MUTED})], "after": 0}],
         size=9.2, line=1.3, after=0)

    footer(s)
    add_notes(s, '[3:30–3:50] 质量上，246 项接口用例全部通过，26 个页面控制台零报错，并发和大数据量两套脚本与原始数据都在仓库里可以复现。边界我也说清楚：未实现的多是低优先级，200 并发和移动端还没验证，优化和安全加固按清单后续做。')
    return s


# =====================================================================
#  Slide 9  结束页
# =====================================================================
def slide_end(prs):
    s = new_slide(prs, DARK_BG)
    rect(s, 9.35, 1.0, 4.6, 4.6, fill="111C30", line=None, radius=0.5)
    rect(s, 0.62, 0.62, 0.9, 0.055, fill=AMBER)
    text(s, 0.62, 0.86, 6.5, 0.3, "汇报结束", size=11, color="F3B574", bold=True, after=0)
    text(s, 0.62, 1.5, 8.4, 0.9, "谢谢，请老师批评指正", size=40, color="FFFFFF", bold=True, line=1.0, after=0)
    text(s, 0.62, 2.55, 8.2, 0.36, "三句话总结这次实践", size=13, color="7C8CA6", after=0)
    lines = [
        ("01", "实测驱动", "100 并发零错误；10 万单把慢查询和索引问题提前暴露。"),
        ("02", "把死锁修掉", "外键 S 锁与触发器 X 锁相互等待，先锁父行后 0 死锁。"),
        ("03", "扩展不改核心", "卖品、多城市、券模板只加不改，票务核心代码零修改。"),
    ]
    yy = 3.08
    for num, t1, t2 in lines:
        text(s, 0.62, yy, 0.62, 0.4, num, size=15, color=AMBER, bold=True, after=0)
        text(s, 1.32, yy - 0.02, 2.0, 0.34, t1, size=14, color="FFFFFF", bold=True, after=0)
        text(s, 3.15, yy, 6.0, 0.34, t2, size=11.5, color="B8C5D8", after=0)
        yy += 0.68
    text(s, 0.62, 6.1, 8.0, 0.3, "宋子谦 · 8208240230 · 计科 2406 · 指导教师 盛津芳", size=10.5, color="8B9CB4", after=0)
    text(s, 0.62, 6.5, 8.0, 0.3, "2026 年 12 月", size=10, color="66768F", after=0)
    add_notes(s, '[3:50–3:55] 总结一下：规则尽量落到数据库，用实测验证正确性，扩展时不动核心。我的汇报结束，谢谢老师，请批评指正。')
    return s


# =====================================================================
#  Backup A：完整 E-R 与表清单
# =====================================================================
def slide_backup_er(prs):
    s = new_slide(prs)
    header(s, "备查 A · 不主动讲", "备查：交易局部 E-R 与 19 张表清单", "备查 A")

    rect(s, ML, 1.58, 7.02, 4.98, fill=CARD, line=LINE, radius=0.05)
    pic(s, os.path.join(FIG, "fig4-2_er_trade.png"), 0.84, 1.72, 6.58, 4.24, border=False)
    text(s, ML + 0.16, 6.08, 6.7, 0.4,
         "交易局部 E-R 图（系统设计报告图 4-2）：一笔订单对应一个场次、包含多张票，明细同时承担“座位占用”联系。全局 E-R 与其余局部图见报告图 4-1、4-3、4-4。",
         size=8.0, color=MUTED, line=1.22, after=0)

    groups = [
        ("影院资源", "t_cinema · t_hall · t_seat", TEAL),
        ("影片排片", "t_movie · t_schedule", TEAL),
        ("交易", "t_user · t_order · t_order_item · t_payment · t_refund", AMBER_DARK),
        ("会员营销", "t_member_level · t_coupon · t_user_coupon", BLUE),
        ("互动与管理", "t_comment · t_admin · t_operation_log", TEAL),
        ("卖品（扩展）", "t_product · t_concession_order · t_concession_item", AMBER_DARK),
    ]
    yy = 1.62
    for name, tables, col in groups:
        rect(s, 7.86, yy, 4.85, 0.66, fill=CARD, line=LINE, radius=0.07)
        text(s, 7.98, yy + 0.09, 1.2, 0.24, name, size=8.8, color=col, bold=True, after=0)
        text(s, 9.12, yy + 0.08, 3.5, 0.48, tables, size=8.4, color=INK2, font=MONO, line=1.2, after=0)
        yy += 0.74
    text(s, 7.86, 6.2, 4.85, 0.36, "完整字段、类型与约束见系统设计报告 5.1—5.16 及实践报告 2.4.2；共 19 基表。",
         size=8.2, color=MUTED, line=1.2, after=0)
    footer(s, "备查页 · 回答“表怎么设计 / 有哪些表”时翻到这里")
    add_notes(s, "备查页 A：老师问 E-R 或表清单时翻到这里。先看交易局部图：用户—订单—明细—座位、订单—场次；"
                 "全局 E-R 在系统设计报告图 4-4；16 张核心表 + 卖品 3 张扩展表，字段细节在报告第 5 章。")
    return s


# =====================================================================
#  Backup B：慢 SQL 与优化清单
# =====================================================================
def slide_backup_sql(prs):
    s = new_slide(prs)
    header(s, "备查 B · 不主动讲", "备查：慢 SQL、执行计划与优化清单", "备查 B")

    cols = [(0.62, 4.5, "慢 SQL（10 万订单 / 2 万场次 / 20 万日志）"), (5.18, 1.25, "耗时"), (6.49, 1.25, "扫描行"), (7.8, 4.9, "原因 / 执行计划")]
    for x, w, lab in cols:
        text(s, x + 0.08, 1.6, w, 0.24, lab, size=8.8, color=INK, bold=True, after=0)
    rows = [
        ("管理端订单列表（5 表 JOIN + ORDER BY created_at）", "1931 ms", "500,017", "t_order 全表扫描（type=ALL，99,240 行）+ filesort；created_at 无索引"),
        ("管理端订单按手机号（LIKE '%…%'）", "2251 ms", "49,620", "前导 % 用不了 uk_phone；10 万单集中在一个用户，命中后再排序"),
        ("统计概览 / 票房趋势 / 影片排行（视图）", "780~1373 ms", "视图 10 万单", "每次实时 JOIN 订单并分组；s 全表 20,020 行 + 临时表 + filesort"),
        ("用户-我的订单 countByQuery", "474 ms", "10 万", "count 复用了带 4 表 JOIN 的 SQL，统计总数做了无意义关联"),
        ("用户-订单状态数量", "372 ms", "10 万", "按状态统计，需回表取 status，10 万次随机读"),
        ("操作日志分页（第 1 页 / 第 1000 页）", "35 / 44 ms", "20 / 20,000", "主键倒序 + LIMIT，走 PRIMARY 倒序扫描，正常"),
    ]
    yy = 1.9
    for i, (a, b, c, d) in enumerate(rows):
        bg = CARD if i % 2 == 0 else "F1F4F8"
        rect(s, ML, yy, CW, 0.5, fill=bg, line=None, radius=0.03)
        text(s, ML + 0.08, yy + 0.13, 4.42, 0.26, a, size=8.4, color=INK2, after=0)
        text(s, 5.18, yy + 0.13, 1.25, 0.26, b, size=8.4, color=RED, bold=True, after=0)
        text(s, 6.49, yy + 0.13, 1.25, 0.26, c, size=8.4, color=BODY, after=0)
        text(s, 7.8, yy + 0.1, 4.82, 0.36, d, size=8.0, color=MUTED, line=1.15, after=0)
        yy += 0.54

    # 优化清单
    text(s, ML, 5.32, 4.0, 0.26, "优化清单与预期", size=10, color=AMBER_DARK, bold=True, after=0)
    plans = [
        ("P0", "t_order(created_at, id) + (status, created_at)；日期改范围条件 → 订单首屏 870 ms 降到 10~30 ms；约 0.5 天"),
        ("P0", "按天汇总表 / 视图缓存 5 分钟 → 概览、票房、排行 1.4 s 降到 50 ms 内；约 1 天"),
        ("P1", "count 去 JOIN + (user_id, status) 覆盖索引 → 474 ms 降到 30~50 ms；手机号精确/前缀 → 2.25 s 降到约 20 ms"),
        ("P2", "日志深分页改游标；连接池上限 10→30；影片列表缓存 60 s；登录限流；较高写入吞吐需把 seat_sold 移出触发器或加队列"),
    ]
    yy = 5.62
    for tag, desc in plans:
        pill(s, ML, yy, 0.46, 0.26, tag, fill=AMBER_SOFT, color=AMBER_DARK, size=7.8)
        text(s, ML + 0.56, yy + 0.02, 11.5, 0.26, desc, size=8.3, color=BODY, after=0)
        yy += 0.3
    text(s, ML, 6.82, 12.09, 0.22,
         "容量：10 万单 + 10 万明细 + 10 万支付 + 2 万场次 + 20 万日志 ≈ 124 MB（约 0.85 KB/订单）；100 万单 ≈ 0.85 GB，1000 万 ≈ 8.5 GB，上百万前应先做 P0/P1。",
         size=8.0, color=MUTED, after=0)
    footer(s, "备查页 · 回答“慢在哪 / 怎么优化 / 数据量多大”时翻到这里")
    add_notes(s, "备查页 B：老师追问慢 SQL 细节、执行计划和优化方案时使用。强调本轮只落地死锁修复，"
                 "索引与汇总表是给出方案、尚未动表；容量按实测 0.85 KB/订单推算。")
    return s


# =====================================================================
#  Backup C：并发完整数据
# =====================================================================
def slide_backup_conc(prs):
    s = new_slide(prs)
    header(s, "备查 C · 不主动讲", "备查：并发压测完整数据与正确性核对", "备查 C")

    # 左：100 并发表
    text(s, ML, 1.58, 5.9, 0.28, "100 并发读（每接口 5 秒，零错误）", size=10, color=INK, bold=True, after=0)
    heads = [(0.62, 2.25, "接口"), (2.87, 1.15, "QPS"), (4.02, 1.2, "P95"), (5.22, 1.3, "带宽")]
    for x, w, lab in heads:
        text(s, x + 0.06, 1.94, w, 0.24, lab, size=8.4, color=MUTED, bold=True, after=0)
    rows = [
        ("影片列表", "857.0", "166.8 ms", "48.7 Mbps"),
        ("场次列表", "1559.8", "74.8 ms", "29.5 Mbps"),
        ("座位图（192 座）", "820.9", "263.9 ms", "68.5 Mbps"),
        ("我的订单", "1656.5", "78.5 ms", "1.0 Mbps"),
        ("混合场景", "1149.6", "161.5 ms", "约 45~50 Mbps"),
    ]
    yy = 2.22
    for i, (a, b, c, d) in enumerate(rows):
        rect(s, ML, yy, 5.98, 0.46, fill=(CARD if i % 2 == 0 else "F1F4F8"), line=None, radius=0.03)
        text(s, ML + 0.08, yy + 0.11, 2.2, 0.24, a, size=8.6, color=INK2, after=0)
        text(s, 2.87, yy + 0.11, 1.15, 0.24, b, size=8.6, color=TEAL, bold=True, after=0)
        text(s, 4.02, yy + 0.11, 1.2, 0.24, c, size=8.6, color=BODY, after=0)
        text(s, 5.22, yy + 0.11, 1.3, 0.24, d, size=8.6, color=BODY, after=0)
        yy += 0.5

    text(s, ML, 4.85, 5.9, 0.28, "10 / 30 / 60 并发 QPS（四接口）", size=9.5, color=INK, bold=True, after=0)
    text(s, ML, 5.18, 5.98, 0.94,
         [{"runs": [("10：", {"bold": True, "color": INK2}), ("影片 836 · 场次 1334 · 座位图 791 · 我的订单 1433", {"color": MUTED})], "after": 4},
          {"runs": [("30：", {"bold": True, "color": INK2}), ("影片 912 · 场次 1614 · 座位图 865 · 我的订单 1733", {"color": MUTED})], "after": 4},
          {"runs": [("60：", {"bold": True, "color": INK2}), ("影片 927 · 场次 1500 · 座位图 922 · 我的订单 1692", {"color": MUTED})], "after": 0}],
         size=8.4, line=1.3, after=0)
    rect(s, ML, 6.2, 5.98, 0.6, fill=BLUE_SOFT, line=None, radius=0.06)
    text(s, ML + 0.14, 6.28, 5.7, 0.46,
         "环境：i7-13650HX（14C/20T）/ 16 GB；服务端与压测同机；Tomcat 200 线程、Hikari 上限 10；Python 多线程。",
         size=8.0, color="2F4E6B", line=1.2, after=0)

    # 右：正确性核对明细
    rx = 6.95
    text(s, rx, 1.58, 5.75, 0.28, "正确性核对：修复前 → 修复后", size=10, color=INK, bold=True, after=0)
    details = [
        ("10 人抢 1 座", "修复前：1 成功 / 4 冲突 / 5 死锁", "修复后：1 成功 / 9 冲突（3002）/ 占座 1"),
        ("10 人抢同 2 座", "修复前：1 成功 / 9 失败（含 4001）", "修复后：1 成功 / 9 失败 / 占座 2"),
        ("10 人领 5 张券", "修复前：5 成功 / 5 拒绝", "修复后：5 成功 / 5 拒绝（3007）/ 剩余 0"),
        ("同一订单 10 并发支付", "修复前：1 成功 / 1 状态拒绝 / 8 死锁", "修复后：1 成功 / 9 拒绝（3005）/ 流水 1 / 积分 +57"),
        ("10 人并发下单不同座", "修复前：2/10 成功 / 8 死锁", "修复后：10/10 成功 / 139 ms"),
    ]
    yy = 1.96
    for t1, before, after in details:
        rect(s, rx, yy, 5.76, 0.88, fill=CARD, line=LINE, radius=0.07)
        text(s, rx + 0.14, yy + 0.08, 5.46, 0.26, t1, size=9.2, color=INK, bold=True, after=0)
        text(s, rx + 0.14, yy + 0.34, 5.46, 0.22, before, size=8.1, color=RED, after=0)
        text(s, rx + 0.14, yy + 0.58, 5.46, 0.22, after, size=8.1, color=TEAL, bold=True, after=0)
        yy += 0.96
    text(s, rx, 6.82 - 0.08, 5.76, 0.24, "完整数据见 docs/00-项目状态/性能测试数据/ 与性能测试报告。",
         size=8.0, color=MUTED, after=0)
    footer(s, "备查页 · 回答“并发怎么测 / 死锁修复前后数据”时翻到这里")
    add_notes(s, "备查页 C：老师追问并发测试细节、修复前后数据或带宽时使用；强调测试与服务端同机，结果偏保守。")
    return s


# =====================================================================
#  Backup D：需求边界、未验证项与后续计划
# =====================================================================
def slide_backup_limits(prs):
    s = new_slide(prs)
    header(s, "备查 D · 不主动讲", "备查：需求边界、未验证项与后续计划", "备查 D")

    blocks = [
        ("未实现 7 项", "F-03 找回密码（中优先级）；F-12 连座推荐、F-21 点赞举报、F-22 我的评论、F-23 站内消息、F-35 订单导出、F-41 时段热度（均为低优先级）。"),
        ("部分实现 5 项", "注册/登录缺验证码与失败锁定；积分只累计不能抵扣；会员等级/积分不能手工调整；会员消费分析只有视图没有页面。"),
        ("未验证", "200 并发、200 场批量排片计时、Firefox / Edge / 手机端、真实网络延迟；并发压测与服务端同机，结果偏理想。"),
        ("安全与优化待补", "数据库仍用 root 账号；令牌无版本号/撤销；登录无限流与失败锁定；订单索引与统计汇总表未落地。"),
    ]
    yy = 1.66
    for tag, desc in blocks:
        pw = 0.44 + len(tag) * 0.13
        rect(s, ML, yy, CW, 0.88, fill=CARD, line=LINE, radius=0.07)
        pill(s, ML + 0.16, yy + 0.16, pw, 0.3, tag, fill=RED_SOFT, color=RED, size=8.4)
        text(s, ML + 0.16 + pw + 0.16, yy + 0.16, CW - pw - 0.6, 0.6, desc, size=9.2, color=BODY, line=1.3, after=0)
        yy += 1.0

    rect(s, ML, 5.72, CW, 0.94, fill=AMBER_SOFT, line=None, radius=0.07)
    text(s, ML + 0.2, 5.86, CW - 0.4, 0.68,
         [{"runs": [("后续顺序：", {"size": 9.6, "bold": True, "color": AMBER_DARK}),
                    ("① 订单 created_at 索引、统计汇总表/缓存、count 去 JOIN、手机号前缀匹配，并复跑 10 万单对比；"
                     "② 低权限数据库账号、令牌版本管理、登录限流；③ 验证码与积分抵扣。", {"size": 9.6, "color": "6B4A25"})], "after": 0}],
         size=9.6, line=1.3, after=0)
    footer(s, "备查页 · 回答“还有什么没做 / 下一步做什么”时翻到这里")
    add_notes(s, "备查页 D：老师追问功能缺口、未验证项或后续计划时使用。正文只保留结论，这里的清单与需求分析报告 F-01~F-42 一一对应。")
    return s


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    slide_cover(prs)
    slide_overview(prs)
    slide_db_design(prs)
    slide_constraints(prs)
    slide_extension(prs)
    slide_concurrency(prs)
    slide_perf(prs)
    slide_quality(prs)
    slide_end(prs)
    slide_backup_er(prs)
    slide_backup_sql(prs)
    slide_backup_conc(prs)
    slide_backup_limits(prs)

    prs.core_properties.title = "影院订票管理系统 · 数据库系统实践答辩"
    prs.core_properties.author = "宋子谦（8208240230）"
    prs.core_properties.subject = "数据库系统实践课程设计答辩"
    prs.save(OUT_PPTX)
    print("生成完成:", OUT_PPTX)
    print("幻灯片数:", len(prs.slides))


if __name__ == "__main__":
    main()
