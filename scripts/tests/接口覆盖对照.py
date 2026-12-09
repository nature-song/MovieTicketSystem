# -*- coding: utf-8 -*-
"""对照系统设计报告的接口清单，检查实现覆盖情况"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:\userfiles\desktop\数据库实践"

# 设计报告中的接口清单（从提取文本中解析）
spec_text = io.open(os.path.join(ROOT, "_doc_text", "系统设计.txt"), encoding="utf-8").read()
spec = {}
for line in spec_text.split("\n"):
    m = re.match(r"^([A-E]-\d{2})\s*\|\s*(GET|POST|PUT|DELETE)\s*\|\s*(\S+)\s*\|\s*(.+?)\s*\|\s*(.+)$", line)
    if m:
        spec[m.group(1)] = {
            "method": m.group(2),
            "path": m.group(3),
            "desc": m.group(4),
            "auth": m.group(5),
        }

print(f"设计报告接口总数: {len(spec)}")

# 从源码解析已实现的路由
controllers = []
for base, _, files in os.walk(os.path.join(ROOT, "backend", "src", "main", "java", "com", "cinema")):
    for f in files:
        if f.endswith("Controller.java"):
            controllers.append(os.path.join(base, f))

implemented = set()
for path in controllers:
    c = io.open(path, encoding="utf-8").read()
    m = re.search(r'@RequestMapping\("([^"]+)"\)', c)
    if not m:
        continue
    base = m.group(1)
    for mm in re.finditer(r'@(Get|Post|Put|Delete)Mapping(?:\("([^"]*)"\))?', c):
        verb = mm.group(1).upper()
        sub = mm.group(2) or ""
        full = (base + sub).replace("//", "/")
        # 路径变量统一成 {id}
        full = re.sub(r"\{[a-zA-Z]+\}", "{id}", full)
        implemented.add((verb, full))

print(f"源码中解析到接口数: {len(implemented)}")
print()

def norm(p):
    return re.sub(r"\{[a-zA-Z]+\}", "{id}", p)

impl_norm = {(v, norm(p)) for v, p in implemented}
spec_norm = {(i, v["method"], norm(v["path"])) for i, v in spec.items()}

print("=== 设计报告有、代码中未找到的接口 ===")
missing = []
for i in sorted(spec):
    v = spec[i]
    if (v["method"], norm(v["path"])) not in impl_norm:
        missing.append(i)
        print(f"  [缺失] {i}  {v['method']:6s} {v['path']:45s} {v['desc']}")
if not missing:
    print("  无")

print()
print("=== 代码中有、设计报告未列出的接口（扩展） ===")
spec_set = {(v["method"], norm(v["path"])) for v in spec.values()}
for verb, path in sorted(implemented, key=lambda x: x[1]):
    if (verb, path) not in spec_set:
        print(f"  [扩展] {verb:6s} {path}")

print()
print(f"结论：规格 {len(spec)} 个，实现覆盖 {len(spec) - len(missing)} 个，缺失 {len(missing)} 个")
