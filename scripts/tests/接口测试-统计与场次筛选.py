# -*- coding: utf-8 -*-
"""E-10 上座率统计 + B-04 场次筛选 测试"""
import json
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
BASE = "http://localhost:8080/api/v1"
R = []


def call(method, path, payload=None, token=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return {}


def ck(name, exp, act, detail=""):
    ok = exp == act
    R.append((name, exp, act, ok, detail))
    print(f"  [{'通过' if ok else '失败'}] {name}{('  ' + detail) if detail else ''}")


def ck_true(name, cond, detail=""):
    R.append((name, True, cond, bool(cond), detail))
    print(f"  [{'通过' if cond else '失败'}] {name}{('  ' + detail) if detail else ''}")


d = call("POST", "/admin/login", {"username": "admin", "password": "admin123"})
AT = d["data"]["token"]
d = call("POST", "/admin/login", {"username": "cinema01", "password": "admin123"})
C1 = d["data"]["token"]

print("=" * 70)
print("E-10 上座率统计")
print("=" * 70)

d = call("GET", "/admin/stats/attendance?days=7", token=AT)
ck("E-10 接口返回成功", 200, d.get("code"))
data = d.get("data") or {}
items = data.get("items") or []
ck_true("E-10 返回场次排行", len(items) > 0, f"{len(items)} 条")
ck_true("E-10 返回区间汇总", data.get("sessionCount") is not None,
        f"场次 {data.get('sessionCount')}，平均上座率 {data.get('avgRate')}%")

if items:
    top = items[0]
    print(f"   第一名: {top.get('movieTitle')} {top.get('hallName')} "
          f"{str(top.get('startTime'))[11:16]} 售出 {top.get('seatSold')}/{top.get('seatTotal')} "
          f"上座率 {top.get('attendanceRate')}%")
    ck_true("E-10 上座率按降序排列",
            all(float(items[i]["attendanceRate"]) >= float(items[i + 1]["attendanceRate"])
                for i in range(len(items) - 1)))
    ck_true("E-10 上座率计算正确",
            abs(float(top["attendanceRate"]) - round(top["seatSold"] * 100.0 / top["seatTotal"], 2)) < 0.05,
            f"{top['seatSold']}/{top['seatTotal']} = {top['attendanceRate']}%")
    ck_true("E-10 场次字段完整",
            all(k in top for k in ("scheduleNo", "cinemaName", "hallName", "movieTitle",
                                   "showDate", "seatTotal", "seatSold", "attendanceRate")))

d = call("GET", "/admin/stats/attendance?days=30&limit=5", token=AT)
ck("E-10 limit 参数生效", 5, len((d.get("data") or {}).get("items") or []))
d = call("GET", "/admin/stats/attendance?days=1", token=AT)
ck_true("E-10 days=1 可用", d.get("code") == 200)

d = call("GET", "/admin/stats/attendance", token=C1)
ck("E-10 影院管理员可访问", 200, d.get("code"))
c1_items = (d.get("data") or {}).get("items") or []
ck_true("E-10 影院管理员只看到本影院",
        all(i["cinemaName"] == "星轶影城（中山路店）" for i in c1_items),
        f"{len(c1_items)} 条")

d = call("GET", "/admin/stats/attendance", token="invalid-token")
ck_true("E-10 无效令牌应拒绝", d.get("code") in (2001, 2002), f"返回 {d.get('code')}")

print()
print("=" * 70)
print("B-04 场次查询筛选")
print("=" * 70)

today = date.today().isoformat()
tomorrow = (date.today() + timedelta(days=1)).isoformat()

d = call("GET", f"/schedules?date={tomorrow}")
ck("B-04 仅按日期查询", 200, d.get("code"))
by_date = d.get("data") or []
ck_true("B-04 返回当日全部场次", len(by_date) > 0, f"{len(by_date)} 场")

d = call("GET", f"/schedules?cinemaId=1&date={tomorrow}")
ck("B-04 按影院+日期查询", 200, d.get("code"))
by_cinema = d.get("data") or []
ck_true("B-04 结果全部属于影院 1", len(by_cinema) > 0, f"{len(by_cinema)} 场")
if by_cinema:
    ck_true("B-04 影院筛选生效",
            all(s["cinemaId"] == 1 for s in by_cinema),
            f"影院集合 {set(s['cinemaId'] for s in by_cinema)}")

d = call("GET", f"/schedules?cinemaId=2&date={tomorrow}")
by_cinema2 = d.get("data") or []
ck_true("B-04 换影院结果不同", set(s["cinemaId"] for s in by_cinema2) == {2},
        f"{len(by_cinema2)} 场")

d = call("GET", f"/schedules?movieId=1&date={tomorrow}")
ck("B-04 影片+日期（原有用法）", 200, d.get("code"))
ck_true("B-04 兼容原有用法", len(d.get("data") or []) > 0, f"{len(d.get('data') or [])} 场")

d = call("GET", f"/schedules?movieId=1&cinemaId=1&date={tomorrow}")
ck("B-04 三个条件组合", 200, d.get("code"))
combo = d.get("data") or []
ck_true("B-04 组合筛选结果正确",
        all(s["movieId"] == 1 and s["cinemaId"] == 1 for s in combo),
        f"{len(combo)} 场")

d = call("GET", "/schedules")
ck("B-04 不传条件默认今天", 200, d.get("code"))
ck_true("B-04 默认今天有数据", len(d.get("data") or []) > 0, f"{len(d.get('data') or [])} 场")

# 不返回已开映与停售
past = [s for s in (d.get("data") or []) if s["startTime"] < __import__("datetime").datetime.now().isoformat()]
ck("B-04 不返回已开映场次", 0, len(past))

total = len(R)
passed = sum(1 for r in R if r[3])
failed = [r for r in R if not r[3]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for n, e, a, ok, det in failed:
    print(f"  失败: {n}：期望 {e}，实际 {a} {det}")
