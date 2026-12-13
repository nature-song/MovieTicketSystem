# -*- coding: utf-8 -*-
"""再插入 10 部经典影片并下载海报"""
import json
import os
import sys
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"
POSTER_DIR = r"D:\userfiles\desktop\数据库实践\backend\uploads\posters"
UA = "CinemaBookingCourseProject/1.0 (educational demo)"

MOVIES = [
    ("P0001", "教父", "The Godfather", 175, "剧情,犯罪", "弗朗西斯·福特·科波拉",
     "马龙·白兰度,阿尔·帕西诺", "柯里昂家族的权力交接，一部关于家庭与背叛的黑帮史诗。", 55),
    ("P0002", "泰坦尼克号", "Titanic (1997 film)", 194, "剧情,爱情", "詹姆斯·卡梅隆",
     "莱昂纳多·迪卡普里奥,凯特·温丝莱特", "一艘巨轮上的短暂相遇，成为跨越阶层的永恒记忆。", 60),
    ("P0003", "辛德勒的名单", "Schindler's List", 195, "剧情,历史", "史蒂文·斯皮尔伯格",
     "连姆·尼森,本·金斯利", "一个德国商人用工厂名单，从战争中救下上千名犹太人。", 55),
    ("P0004", "楚门的世界", "The Truman Show", 103, "剧情,科幻", "彼得·威尔",
     "金·凯瑞,劳拉·琳妮", "楚门的一生都是一场直播，他决定走向真实的门外。", 45),
    ("P0005", "指环王：护戒使者", "The Lord of the Rings: The Fellowship of the Ring", 178,
     "奇幻,冒险", "彼得·杰克逊", "伊利亚·伍德,伊恩·麦克莱恩",
     "一枚魔戒牵动中土命运，九人护戒队踏上远征。", 55),
    ("P0006", "哈利·波特与魔法石", "Harry Potter and the Philosopher's Stone (film)", 152,
     "奇幻,冒险", "克里斯·哥伦布", "丹尼尔·雷德克里夫,艾玛·沃森",
     "十一岁的哈利收到霍格沃茨的录取通知，魔法世界的大门就此打开。", 50),
    ("P0007", "狮子王", "The Lion King", 88, "动画,冒险", "罗伯·明可夫",
     "乔纳森·泰勒·托马斯,马修·布罗德里克", "小狮子辛巴在失去父亲后流浪成长，最终回到荣耀石。", 40),
    ("P0008", "这个杀手不太冷", "Léon: The Professional", 110, "动作,剧情", "吕克·贝松",
     "让·雷诺,娜塔莉·波特曼", "孤独的杀手收留了邻家女孩，两个边缘人互相照亮。", 45),
    ("P0009", "霸王别姬", "Farewell My Concubine (film)", 171, "剧情,爱情", "陈凯歌",
     "张国荣,张丰毅,巩俐", "两个京剧伶人半个世纪的命运纠葛，戏里戏外都是人生。", 50),
    ("P0010", "让子弹飞", "Let the Bullets Fly", 132, "剧情,动作", "姜文",
     "姜文,葛优,周润发", "土匪、县长与恶霸同坐一桌，一场荒诞又犀利的博弈。", 45),
]


def api(method, path, payload=None, token=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return json.loads(e.read().decode() or "{}")


def wiki_poster(lang, title):
    def call(params):
        url = f"https://{lang}.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode())

    d = call({"action": "query", "titles": title, "prop": "images",
              "imlimit": "100", "format": "json", "redirects": "1"})
    page = next(iter(d.get("query", {}).get("pages", {}).values()), None)
    if not page or "missing" in page:
        return None
    imgs = [i["title"] for i in page.get("images", [])]
    cands = [t for t in imgs if "poster" in t.lower() and t.lower().endswith((".jpg", ".png"))]
    if not cands:
        return None
    info = call({"action": "query", "titles": cands[0], "prop": "imageinfo",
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
    return len(data)


d = api("POST", "/admin/login", {"username": "admin", "password": "admin123"})
AT = d["data"]["token"]
existing = {m["title"] for m in (api("GET", "/admin/movies?page=1&size=100", token=AT)
                                 .get("data", {}).get("records") or [])}

for key, title, wiki, duration, genre, director, actors, intro, price in MOVIES:
    if title in existing:
        print("已存在，跳过:", title)
        continue
    dest = os.path.join(POSTER_DIR, key + ".jpg")
    ok = False
    if not os.path.exists(dest):
        url = wiki_poster("en", wiki)
        if url:
            try:
                size = download(url, dest)
                ok = True
                print(f"  海报 {title}: {size // 1024}KB")
            except Exception as e:
                print(f"  海报失败 {title}: {e}")
    else:
        ok = True
    r = api("POST", "/admin/movies", {
        "title": title, "movieNo": key, "genre": genre, "director": director,
        "actors": actors, "country": "美国", "language": "国语", "duration": duration,
        "releaseDate": "2026-11-20", "offlineDate": "2027-03-31",
        "intro": intro, "poster": "/uploads/posters/" + key + ".jpg" if ok else "",
        "status": 1,
    }, AT)
    print(f"  插入 {title}: {r.get('code')}")
