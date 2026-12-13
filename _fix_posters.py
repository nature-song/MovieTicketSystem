# -*- coding: utf-8 -*-
"""补齐缺失海报：放宽匹配规则，然后按标题回写数据库 poster 字段"""
import json
import os
import sys
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"
POSTER_DIR = r"D:\userfiles\desktop\数据库实践\backend\uploads\posters"
UA = "CinemaBookingCourseProject/1.0 (educational demo)"

# 标题 -> (文件前缀, 维基候选页面)
TARGETS = {
    "教父": ("P0001", [("en", "The Godfather"), ("zh", "教父 (电影)")]),
    "辛德勒的名单": ("P0003", [("en", "Schindler's List"), ("zh", "辛德勒的名单")]),
    "楚门的世界": ("P0004", [("en", "The Truman Show"), ("zh", "楚门的世界")]),
    "指环王：护戒使者": ("P0005", [("en", "The Lord of the Rings: The Fellowship of the Ring"),
                                   ("zh", "指环王：护戒使者")]),
    "哈利·波特与魔法石": ("P0006", [("en", "Harry Potter and the Philosopher's Stone (film)"),
                                     ("zh", "哈利·波特与魔法石 (电影)")]),
    "让子弹飞": ("P0010", [("en", "Let the Bullets Fly"), ("zh", "让子弹飞")]),
}


def api(method, path, payload=None, token=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())


def call_wiki(lang, params):
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())


def find_image(lang, title):
    try:
        d = call_wiki(lang, {"action": "query", "titles": title, "prop": "images",
                             "imlimit": "100", "format": "json", "redirects": "1"})
    except Exception:
        return None
    page = next(iter(d.get("query", {}).get("pages", {}).values()), None)
    if not page or "missing" in page:
        return None
    imgs = [i["title"] for i in page.get("images", [])]
    bad = ("icon", "logo", "flag", "commons", "wikidata", "symbol", "map", "edit", "ambox", "question")
    cands = [t for t in imgs
             if t.lower().endswith((".jpg", ".jpeg", ".png"))
             and not any(b in t.lower() for b in bad)]
    if not cands:
        return None
    poster_like = [t for t in cands if "poster" in t.lower()]
    pick = (poster_like or cands)[0]
    info = call_wiki(lang, {"action": "query", "titles": pick, "prop": "imageinfo",
                            "iiprop": "url", "format": "json"})
    p = next(iter(info.get("query", {}).get("pages", {}).values()), {})
    ii = p.get("imageinfo") or []
    return ii[0]["url"] if ii else None


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
    if len(data) < 5000:
        raise ValueError("过小")
    open(dest, "wb").write(data)


AT = api("POST", "/admin/login", {"username": "admin", "password": "admin123"})["data"]["token"]
movies = api("GET", "/admin/movies?page=1&size=100", token=AT)["data"]["records"]

ok_list, fail_list = [], []
for title, (prefix, cands) in TARGETS.items():
    dest = os.path.join(POSTER_DIR, prefix + ".jpg")
    if not os.path.exists(dest):
        got = False
        for lang, page in cands:
            url = find_image(lang, page)
            if not url:
                continue
            try:
                download(url, dest)
                got = True
                break
            except Exception:
                continue
        if not got:
            fail_list.append(title)
            continue
    ok_list.append((title, prefix))

for title, prefix in ok_list:
    # 找到影片 ID 后调用上传接口不方便，直接由 SQL 更新（外部脚本）
    print(f"OK {title} -> {prefix}.jpg")

print("\n缺海报:", fail_list if fail_list else "无")

# 生成 SQL 供执行
lines = ["USE cinema_booking;"]
for title, prefix in ok_list:
    safe = title.replace("'", "''")
    lines.append(
        f"UPDATE t_movie SET poster='/uploads/posters/{prefix}.jpg' WHERE title='{safe}';")
open(r"D:\userfiles\desktop\数据库实践\_fix_posters.sql", "w", encoding="utf-8").write("\n".join(lines))
print("SQL 已生成 _fix_posters.sql")
