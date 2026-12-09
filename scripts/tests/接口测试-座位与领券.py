# -*- coding: utf-8 -*-
"""D-12 座位调整 + 领券中心 测试"""
import json
import sys
import urllib.error
import urllib.request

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
d = call("POST", "/auth/login", {"phone": "13800000003", "password": "123456"})
UT = d["data"]["token"]

print("=" * 70)
print("D-12 单个座位调整")
print("=" * 70)

d = call("GET", "/admin/halls?cinemaId=1", token=AT)
halls = d.get("data") or []
ck_true("取到影厅", len(halls) > 0)
hall_id = halls[0]["id"] if halls else None

d = call("GET", f"/admin/halls/{hall_id}/seat-layout", token=AT)
seats = d.get("data") or []
ck_true("取到座位列表", len(seats) > 0, f"{len(seats)} 个座位")
# 首位座位可能已被种子订单占用，从中间挑一个，遇占用继续顺延
seat = None
for candidate in seats[len(seats) // 2:] + seats[:len(seats) // 2]:
    d0 = call("PUT", f"/admin/seats/{candidate['id']}", {"seatType": 0, "status": 1}, token=AT)
    if d0.get("code") == 200:
        seat = candidate
        break

if seat:
    sid = seat["id"]
    d = call("GET", f"/admin/seats/{sid}", token=AT)
    ck("座位详情", 200, d.get("code"))

    # 改为情侣座
    d = call("PUT", f"/admin/seats/{sid}", {"seatType": 1, "status": 1}, token=AT)
    ck("改为情侣座", 200, d.get("code"))
    ck("类型已更新", 1, (d.get("data") or {}).get("seatType"))

    # 停用
    d = call("PUT", f"/admin/seats/{sid}", {"seatType": 1, "status": 0}, token=AT)
    ck("停用座位", 200, d.get("code"))
    ck("状态已更新", 0, (d.get("data") or {}).get("status"))

    # 恢复
    d = call("PUT", f"/admin/seats/{sid}", {"seatType": 0, "status": 1}, token=AT)
    ck("恢复为普通可售", 200, d.get("code"))

    # 非法类型
    d = call("PUT", f"/admin/seats/{sid}", {"seatType": 9, "status": 1}, token=AT)
    ck("非法座位类型应拒绝", 1001, d.get("code"))

    # 不存在座位
    d = call("PUT", "/admin/seats/999999", {"seatType": 0, "status": 1}, token=AT)
    ck("不存在座位应报错", 3011, d.get("code"))

    # 未登录
    d = call("PUT", f"/admin/seats/{sid}", {"seatType": 0, "status": 1})
    ck_true("未登录应拒绝", d.get("code") in (2001, 2002), f"返回 {d.get('code')}")

    # 影院管理员跨影院：用影院 2 的座位
    d = call("GET", "/admin/halls?cinemaId=2", token=AT)
    halls2 = d.get("data") or []
    if halls2:
        d = call("GET", f"/admin/halls/{halls2[0]['id']}/seat-layout", token=AT)
        seats2 = d.get("data") or []
        if seats2:
            d = call("PUT", f"/admin/seats/{seats2[0]['id']}", {"seatType": 0, "status": 1}, token=C1)
            ck("影院管理员改其他影院座位应拒绝", 2002, d.get("code"))

print()
print("=" * 70)
print("领券中心")
print("=" * 70)

d = call("GET", "/coupons/claimable", token=UT)
ck("可领券列表", 200, d.get("code"))
templates = d.get("data") or []
ck_true("有可领券模板", len(templates) > 0, f"{len(templates)} 种")
for t in templates:
    print(f"   {t['name']} 剩余 {t['remainQty']} 已领={t['claimed']}")

unclaimed = [t for t in templates if not t["claimed"]]
if unclaimed:
    t = unclaimed[0]
    before = t["remainQty"]
    d = call("POST", f"/coupons/{t['id']}/claim", token=UT)
    ck("领取优惠券", 200, d.get("code"))

    d = call("GET", "/coupons/claimable", token=UT)
    after = next((x for x in (d.get("data") or []) if x["id"] == t["id"]), None)
    if after:
        ck("库存减一", before - 1, after["remainQty"])
        ck("标记为已领取", True, after["claimed"])

    d = call("GET", "/user/coupons?status=0", token=UT)
    ck_true("领取后出现在我的优惠券",
            any(c["couponId"] == t["id"] for c in (d.get("data") or [])))

    # 重复领取
    d = call("POST", f"/coupons/{t['id']}/claim", token=UT)
    ck_true("重复领取应拒绝", d.get("code") == 3007, f"返回 {d.get('code')} {d.get('message','')}")

d = call("GET", "/coupons/claimable")
ck("未登录不可查询领券中心", 2001, d.get("code"))

d = call("POST", "/coupons/1/claim")
ck("未登录不可领券", 2001, d.get("code"))

d = call("POST", "/coupons/999999/claim", token=UT)
ck("不存在的券应报错", 3007, d.get("code"))

total = len(R)
passed = sum(1 for r in R if r[3])
failed = [r for r in R if not r[3]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for n, e, a, ok, det in failed:
    print(f"  失败: {n}：期望 {e}，实际 {a} {det}")
