# -*- coding: utf-8 -*-
"""限流后重试：等 45 秒，逐个下载缺失海报（每次间隔 3 秒）"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
POSTER_DIR = r"D:\userfiles\desktop\数据库实践\backend\uploads\posters"
UA = "CinemaBookingCourseProject/1.0 (educational demo)"

# 全部新影片：文件前缀 -> 维基候选（中英）
CANDIDATES = {
    "P0001": [("en", "The Godfather"), ("zh", "教父 (电影)")],
    "P0002": [("en", "Titanic (1997 film)")],
    "P0003": [("en", "Schindler's List"), ("zh", "辛德勒的名单")],
    "P0004": [("en", "The Truman Show"), ("zh", "楚门的世界")],
    "P0005": [("en", "The Lord of the Rings: The Fellowship of the Ring"), ("zh", "指环王：护戒使者")],
    "P0006": [("en", "Harry Potter and the Philosopher's Stone (film)"), ("zh", "哈利·波特与魔法石 (电影)")],
    "P0007": [("en", "The Lion King")],
    "P0008": [("en", "Léon: The Professional")],
    "P0009": [("en", "Farewell My Concubine (film)"), ("zh", "霸王别姬 (电影)")],
    "P0010": [("en", "Let the Bullets Fly"), ("zh", "让子弹飞")],
}

# 仍缺文件的
missing = [k for k in CANDIDATES if not os.path.exists(os.path.join(POSTER_DIR, k + ".jpg"))]
print("缺少海报:", missing)
if missing:
    print("等待 45 秒避开限流…")
    time.sleep(45)


def wiki_get(lang, params):
    url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def find_image(lang, title):
    try:
        d = wiki_get(lang, {"action": "query", "titles": title, "prop": "images",
                            "imlimit": "100", "format": "json", "redirects": "1"})
    except Exception as e:
        print(f"    {lang} 查询失败 {e}")
        return None
    page = next(iter(d.get("query", {}).get("pages", {}).values()), None)
    if not page or "missing" in page:
        return None
    imgs = [i["title"] for i in page.get("images", [])]
    bad = ("icon", "logo", "flag", "commons", "wikidata", "symbol", "map", "edit", "ambox")
    cands = [t for t in imgs
             if t.lower().endswith((".jpg", ".jpeg", ".png"))
             and not any(b in t.lower() for b in bad)]
    if not cands:
        return None
    poster_like = [t for t in cands if "poster" in t.lower()]
    pick = (poster_like or cands)[0]
    try:
        info = wiki_get(lang, {"action": "query", "titles": pick, "prop": "imageinfo",
                               "iiprop": "url", "format": "json"})
    except Exception as e:
        print(f"    取地址失败 {e}")
        return None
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
    return len(data)


ok, fail = [], []
for key in missing:
    dest = os.path.join(POSTER_DIR, key + ".jpg")
    got = False
    for lang, page in CANDIDATES[key]:
        url = find_image(lang, page)
        time.sleep(2.5)
        if not url:
            continue
        try:
            size = download(url, dest)
            print(f"  {key} 成功 {size // 1024}KB")
            ok.append(key)
            got = True
            break
        except Exception as e:
            print(f"  {key} 下载失败 {e}")
    if not got:
        fail.append(key)
    time.sleep(2.5)

print("成功:", ok)
print("仍缺:", fail)

# 有海报的写回数据库
lines = ["USE cinema_booking;"]
TITLES = {
    "P0001": "教父", "P0002": "泰坦尼克号", "P0003": "辛德勒的名单", "P0004": "楚门的世界",
    "P0005": "指环王：护戒使者", "P0006": "哈利·波特与魔法石", "P0007": "狮子王",
    "P0008": "这个杀手不太冷", "P0009": "霸王别姬", "P0010": "让子弹飞",
}
for key, title in TITLES.items():
    if os.path.exists(os.path.join(POSTER_DIR, key + ".jpg")):
        lines.append(f"UPDATE t_movie SET poster='/uploads/posters/{key}.jpg' WHERE title='{title}';")
open(r"D:\userfiles\desktop\数据库实践\_fix_posters2.sql", "w", encoding="utf-8").write("\n".join(lines))
print("SQL 已生成")
