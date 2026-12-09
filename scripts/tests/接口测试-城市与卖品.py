# -*- coding: utf-8 -*-
"""多城市 + 卖品接口测试"""
import json
import sys
import urllib.error
import time
import urllib.parse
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


d = call("POST", "/auth/login", {"phone": "13800000001", "password": "123456"})
UT = d["data"]["token"]
d = call("POST", "/admin/login", {"username": "admin", "password": "admin123"})
AT = d["data"]["token"]

print("=" * 70)
print("多城市")
print("=" * 70)

d = call("GET", "/cinemas/cities")
ck("城市列表", 200, d.get("code"))
cities = d.get("data") or []
print("   城市:", cities)
ck_true("包含杭州", "杭州" in cities or "杭州市" in cities)

d = call("GET", "/cinemas")
ck("全部影院", 200, d.get("code"))
all_count = len(d.get("data") or [])
print("   全部影院:", all_count, "家")

# 添加一个上海影院来验证过滤
TEST_CITY = "上海" + str(int(time.time()) % 100000)
d = call("POST", "/admin/cinemas", {
    "name": "欣欣影城（" + TEST_CITY + "测试店）", "city": TEST_CITY,
    "address": "测试地址 1 号",
    "phone": "021-88888888", "openTime": "09:00", "closeTime": "23:30", "intro": "测试城市过滤用",
}, token=AT)
ck_true("新增上海影院", d.get("code") == 200, f"返回 {d.get('code')} {d.get('message','')}")
shanghai_id = (d.get("data") or {}).get("id")

d = call("GET", "/cinemas/cities")
cities = d.get("data") or []
ck_true("城市列表包含新城市", TEST_CITY in cities, str(cities))

d = call("GET", "/cinemas?city=" + urllib.parse.quote(TEST_CITY))
sh_list = d.get("data") or []
ck_true("按新城市过滤只返回该城市店",
        len(sh_list) == 1 and all(x["city"] == TEST_CITY for x in sh_list),
        f"{len(sh_list)} 家: {[c['name'] for c in sh_list]}")

d = call("GET", "/cinemas?city=" + urllib.parse.quote("杭州"))
hz_list = d.get("data") or []
ck_true("按杭州过滤返回杭州店",
        all("杭州" in (c["city"] or "") for c in hz_list) and len(hz_list) >= 1,
        f"{len(hz_list)} 家")

print()
print("=" * 70)
print("卖品")
print("=" * 70)

d = call("GET", "/concessions/products?cinemaId=1")
ck("商品列表", 200, d.get("code"))
products = d.get("data") or []
ck("本影院 5 种商品", 5, len(products))
for p in products:
    print(f"   {p['name']} ¥{p['price']} 库存 {p['stock']}")

if products:
    p1 = products[0]
    p2 = products[1]
    before1 = p1["stock"]
    before2 = p2["stock"]

    # 下单
    d = call("POST", "/concessions/orders", {
        "cinemaId": 1,
        "items": [
            {"productId": p1["id"], "quantity": 2},
            {"productId": p2["id"], "quantity": 1},
        ],
    }, token=UT)
    ck("创建卖品订单", 200, d.get("code"))
    order = d.get("data") or {}
    expected_total = round(float(p1["price"]) * 2 + float(p2["price"]) * 1, 2)
    ck("金额由服务端计算", expected_total, round(float(order.get("totalAmount", 0)), 2))
    ck_true("明细正确", len(order.get("items") or []) == 2, f"{len(order.get('items') or [])} 条")
    ck("下单后状态为待支付", 0, order.get("status"))
    ck("下单时无取货码", None, order.get("pickupCode"))

    oid = order["id"]

    # 库存已扣
    d = call("GET", "/concessions/products?cinemaId=1")
    after = {x["id"]: x["stock"] for x in (d.get("data") or [])}
    ck("库存扣减 2", before1 - 2, after.get(p1["id"]))
    ck("库存扣减 1", before2 - 1, after.get(p2["id"]))

    # 支付
    d = call("POST", f"/concessions/orders/{oid}/pay", token=UT)
    ck("支付成功", 200, d.get("code"))
    order = d.get("data") or {}
    ck("支付后状态为已支付", 1, order.get("status"))
    ck_true("生成 8 位取货码", bool(order.get("pickupCode")) and len(order["pickupCode"]) == 8,
            order.get("pickupCode"))

    # 重复支付
    d = call("POST", f"/concessions/orders/{oid}/pay", token=UT)
    ck("重复支付应拒绝", 3005, d.get("code"))

    # 我的订单
    d = call("GET", "/concessions/orders", token=UT)
    ck("我的卖品订单", 200, d.get("code"))
    ck_true("列表包含新订单", any(o["id"] == oid for o in (d.get("data") or [])))

    # 详情越权（用户2）
    d = call("POST", "/auth/login", {"phone": "13800000002", "password": "123456"})
    UT2 = d["data"]["token"]
    d = call("GET", f"/concessions/orders/{oid}", token=UT2)
    ck("他人订单不可见", 3004, d.get("code"))

    # 管理端核销
    d = call("GET", "/admin/concessions/orders", token=AT)
    ck("管理端订单列表", 200, d.get("code"))
    d = call("PUT", f"/admin/concessions/orders/{oid}/verify", token=AT)
    ck("核销成功", 200, d.get("code"))
    d = call("GET", f"/concessions/orders/{oid}", token=UT)
    ck("核销后状态为已取货", 2, (d.get("data") or {}).get("status"))
    d = call("PUT", f"/admin/concessions/orders/{oid}/verify", token=AT)
    ck("重复核销应拒绝", 3005, d.get("code"))

    # 取消流程（新订单）与库存返还
    d = call("POST", "/concessions/orders", {
        "cinemaId": 1, "items": [{"productId": p1["id"], "quantity": 1}],
    }, token=UT)
    ck("再下一单", 200, d.get("code"))
    oid2 = d["data"]["id"]
    d = call("PUT", f"/concessions/orders/{oid2}/cancel", token=UT)
    ck("取消成功", 200, d.get("code"))
    d = call("GET", "/concessions/products?cinemaId=1")
    after2 = {x["id"]: x["stock"] for x in (d.get("data") or [])}
    # 订单2：创建时 -1，取消后 +1，净变化为 0，库存应回到第一单扣减后的值
    ck("取消后库存返还", after.get(p1["id"]), after2.get(p1["id"]))

    # 库存不足
    d = call("POST", "/concessions/orders", {
        "cinemaId": 1, "items": [{"productId": p1["id"], "quantity": 99999}],
    }, token=UT)
    ck_true("库存不足应拒绝", d.get("code") != 200, f"返回 {d.get('code')} {d.get('message','')}")

    # 商品不属于该影院
    d = call("POST", "/concessions/orders", {
        "cinemaId": 2, "items": [{"productId": p1["id"], "quantity": 1}],
    }, token=UT)
    ck_true("跨影院商品应拒绝", d.get("code") != 200, f"返回 {d.get('code')} {d.get('message','')}")

# 清理上海影院
if shanghai_id:
    d = call("PUT", f"/admin/cinemas/{shanghai_id}/status?status=0", token=AT)
    ck("停用上海影院（测试清理）", 200, d.get("code"))

total = len(R)
passed = sum(1 for r in R if r[3])
failed = [r for r in R if not r[3]]
print()
print("=" * 70)
print(f"共 {total} 项，通过 {passed} 项，失败 {len(failed)} 项")
print("=" * 70)
for n, e, a, ok, det in failed:
    print(f"  失败: {n}：期望 {e}，实际 {a} {det}")
