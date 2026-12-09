# -*- coding: utf-8 -*-
"""C-07 优惠券与下单抵扣测试"""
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


d = call("POST", "/auth/login", {"phone": "13800000001", "password": "123456"})
T1 = d["data"]["token"]
d = call("POST", "/auth/login", {"phone": "13800000002", "password": "123456"})
T2 = d["data"]["token"]

print("=" * 70)
print("C-07 我的优惠券")
print("=" * 70)

d = call("GET", "/user/coupons", token=T1)
ck("C-07 返回成功", 200, d.get("code"))
coupons = d.get("data") or []
ck_true("C-07 有优惠券数据", len(coupons) > 0, f"{len(coupons)} 张")
for c in coupons:
    print(f"   {c['name']} 类型={c['couponType']} 面额={c['faceValue']} "
          f"折扣={c['discountRate']} 门槛={c['minAmount']} 状态={c['status']} 影片={c.get('movieTitle')}")

ck("C-07 未登录应拒绝", 2001, call("GET", "/user/coupons").get("code"))

d = call("GET", "/user/coupons?status=0", token=T1)
unused = d.get("data") or []
ck_true("C-07 按状态筛选", all(c["status"] == 0 for c in unused), f"{len(unused)} 张未使用")
ck_true("C-07 返回有效期与门槛", all("validEnd" in c and "minAmount" in c for c in unused))

print()
print("=" * 70)
print("下单抵扣")
print("=" * 70)

# 找一个未来场次（影片 1 流浪地球 3，科幻片 9 折券限该片）
tomorrow = (date.today() + timedelta(days=1)).isoformat()
d = call("GET", f"/schedules?movieId=1&date={tomorrow}")
scheds = d.get("data") or []
ck_true("测试场次可用", len(scheds) > 0)
sid = scheds[0]["id"] if scheds else None
base_price = float(scheds[0]["basePrice"]) if scheds else 0
print(f"   场次 {sid} 票价 {base_price}")

d = call("GET", f"/schedules/{sid}/seats")
free = [s["id"] for s in ((d.get("data") or {}).get("seats") or []) if s["state"] == 0]
ck_true("场次有空座", len(free) >= 6, f"{len(free)} 个")

# 满 100 减 25 券：2 张票，折后金额需 >= 100
coupon_full = next((c for c in unused if c["couponType"] == 1 and float(c["minAmount"]) >= 100), None)
coupon_scope = next((c for c in unused if c["scopeType"] == 1), None)

if coupon_full:
    d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free[0:2],
                                 "userCouponId": coupon_full["id"]}, token=T1)
    ck("使用满减券下单", 200, d.get("code"))
    o = d.get("data") or {}
    if o:
        total = float(o["totalAmount"])
        pay = float(o["payAmount"])
        disc = float(o["discountAmount"])
        coupon_amt = float(o["couponAmount"])
        expected = round(total * 0.92, 2)
        expected_pay = round(expected - 25, 2)
        ck("券抵扣金额写单", 25.0, coupon_amt)
        ck_true("实付 = 票面×折扣 − 券", abs(pay - expected_pay) < 0.02,
                f"票面 {total} 折后 {expected} 券 {coupon_amt} 实付 {pay} 期望 {expected_pay}")
        order_with_coupon = o["id"]
        # 券应为已使用
        d2 = call("GET", "/user/coupons?status=1", token=T1)
        used = d2.get("data") or []
        ck_true("券状态变为已使用", any(c["id"] == coupon_full["id"] for c in used), f"{len(used)} 张")

        # 重复使用同一张券
        d2 = call("POST", "/orders", {"scheduleId": sid, "seatIds": free[2:3],
                                      "userCouponId": coupon_full["id"]}, token=T1)
        ck("重复使用同一张券应拒绝", 3007, d2.get("code"))

        # 取消订单应返还券
        call("PUT", f"/orders/{order_with_coupon}/cancel", token=T1)
        d2 = call("GET", "/user/coupons?status=0", token=T1)
        back = d2.get("data") or []
        ck_true("取消订单后券已返还", any(c["id"] == coupon_full["id"] for c in back),
                f"{len(back)} 张可用")

# 指定影片券：科幻片 9 折券（movie 1）用于非该影片场次应失败
if coupon_scope:
    d = call("GET", f"/schedules?movieId=2&date={tomorrow}")
    other = (d.get("data") or [])
    if other:
        sid2 = other[0]["id"]
        d2 = call("POST", "/orders", {"scheduleId": sid2, "seatIds": [1],
                                      "userCouponId": coupon_scope["id"]}, token=T1)
        ck_true("指定影片券用于其他影片应拒绝", d2.get("code") == 3007,
                f"返回 {d2.get('code')} {d2.get('message','')}")

# 门槛不足
coupon_threshold = next((c for c in unused if c["couponType"] == 1 and float(c["minAmount"]) >= 50
                         and float(c["minAmount"]) < 100), None)
if coupon_threshold:
    d2 = call("POST", "/orders", {"scheduleId": sid, "seatIds": free[3:4],
                                  "userCouponId": coupon_threshold["id"]}, token=T1)
    # 单张票折后约 52 元，满 50 可满足；满 100 的才不满足
    print(f"   满 50 减 10 单张票 -> code={d2.get('code')}")

# 别人的券
d = call("GET", "/user/coupons", token=T2)
other_coupons = d.get("data") or []
if other_coupons:
    d2 = call("POST", "/orders", {"scheduleId": sid, "seatIds": free[4:5],
                                  "userCouponId": other_coupons[0]["id"]}, token=T1)
    ck("使用他人优惠券应拒绝", 3007, d2.get("code"))

# 无券下单金额对比
d = call("POST", "/orders", {"scheduleId": sid, "seatIds": free[5:6]}, token=T1)
ck("不使用券下单", 200, d.get("code"))
if d.get("code") == 200:
    o = d["data"]
    ck("无券时券抵扣为 0", 0.0, float(o["couponAmount"]))

total = len(R)
passed = sum(1 for r in R if r[3])
failed = [r for r in R if not r[3]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for n, e, a, ok, det in failed:
    print(f"  失败: {n}：期望 {e}，实际 {a} {det}")
