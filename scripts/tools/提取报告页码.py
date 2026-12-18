# -*- coding: utf-8 -*-
"""从 PDF 提取标题页码，生成 page_map.json"""
import io
import json
import os
import re
import sys

from pypdf import PdfReader

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"D:\userfiles\desktop\数据库实践"
BUILD = os.path.join(ROOT, "docs", "09-课程实践报告", "_build")
PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BUILD, "pass1.pdf")
HEADINGS = os.path.join(BUILD, "headings.json")
OUT = os.path.join(BUILD, "page_map.json")

reader = PdfReader(PDF)
pages = []
for p in reader.pages:
    t = p.extract_text() or ""
    pages.append(re.sub(r"\s+", "", t))  # 去掉所有空白（含全角空格）
print("PDF 页数:", len(pages))

# 正文起始页：包含前言第一段特征句
marker = "这份实践报告是《数据库系统实践》课程设计"
body_start = None
for i, t in enumerate(pages):
    if marker in t:
        body_start = i
        break
if body_start is None:
    print("未找到正文起始标记！前几页内容预览：")
    for i in range(min(8, len(pages))):
        print(f"--- 页 {i+1} ---", pages[i][:120])
    sys.exit(1)
print("正文起始 PDF 页:", body_start + 1, "（正文第 1 页）")

headings = json.load(io.open(HEADINGS, encoding="utf-8"))
page_map = {}
missing = []
cur = body_start
for h in headings:
    text = h["text"]
    norm = re.sub(r"\s+", "", text)
    found = None
    for i in range(cur, len(pages)):
        if norm in pages[i]:
            found = i
            break
    if found is None:
        # 去掉编号再试一次
        alt = re.sub(r"^(第\d+章|\d+(\.\d+)*)", "", norm)
        for i in range(cur, len(pages)):
            if alt and alt in pages[i]:
                found = i
                break
    if found is None:
        missing.append(text)
        continue
    cur = found
    page_map[text] = found - body_start + 1

io.open(OUT, "w", encoding="utf-8").write(json.dumps(page_map, ensure_ascii=False, indent=1))
print("提取页码:", len(page_map), "/", len(headings))
if missing:
    print("未定位到的标题:", missing)
for k in list(page_map)[:12]:
    print(f"  {k} -> {page_map[k]}")

# 检查目录页数（正文起始页之前的页数）
print("目录/封面页数:", body_start)
